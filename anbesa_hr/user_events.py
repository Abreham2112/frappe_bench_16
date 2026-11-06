import frappe

# Central Map: Add any future Role Profile -> Module Profile mapping here!
ROLE_TO_MODULE_PROFILE_MAP = {
    "ESS Profile": "ESS Module Profile",
    "MSS Profile": "MSS Module Profile",
    "HR Profile": "HR Module Profile",
}


def sync_user_module_profile(doc, method=None):
    """
    Automatically applies the mapped Module Profile and copies blocked modules
    whenever a Role Profile is assigned to a User.
    Supports both single link (role_profile_name) and v16 multi-select (role_profiles).
    """
    # 1. Collect all assigned role profiles
    assigned_profiles = []
    if getattr(doc, "role_profile_name", None):
        assigned_profiles.append(doc.role_profile_name)
    if getattr(doc, "role_profiles", None):
        for row in doc.role_profiles:
            if getattr(row, "role_profile", None):
                assigned_profiles.append(row.role_profile)

    # 2. Check if any assigned profile has a mapped Module Profile
    target_module_profile = None
    for rp in assigned_profiles:
        if rp in ROLE_TO_MODULE_PROFILE_MAP:
            target_module_profile = ROLE_TO_MODULE_PROFILE_MAP[rp]
            break

    # Fallback: If roles were assigned directly without a Role Profile
    if not target_module_profile and getattr(doc, "roles", None):
        user_roles = [r.role for r in doc.roles if getattr(r, "role", None)]
        if "HR Manager" in user_roles or "HR User" in user_roles:
            target_module_profile = "HR Module Profile"
        elif "Leave Approver" in user_roles or "Expense Approver" in user_roles:
            target_module_profile = "MSS Module Profile"
        elif "Employee" in user_roles and len(user_roles) <= 3:
            target_module_profile = "ESS Module Profile"

    # 3. Apply the module profile and copy blocked modules
    if target_module_profile:
        doc.module_profile = target_module_profile
        if frappe.db.exists("Module Profile", target_module_profile):
            mp = frappe.get_doc("Module Profile", target_module_profile)
            doc.set("block_modules", [])
            for row in mp.block_modules:
                doc.append("block_modules", {"module": row.module})
    elif not assigned_profiles:
        # If all role profiles were removed, clear the module profile
        doc.module_profile = ""
        doc.set("block_modules", [])


def sync_users_on_module_profile_change(doc, method=None):
    """
    Whenever a Module Profile is updated in Desk, automatically cascade
    the change to ALL users:
    1. Users who already have user.module_profile == doc.name
    2. PLUS users who have the matching Role Profile (even if module_profile was blank before)
    Works for 1,000+ users automatically!
    """
    # Find which Role Profiles map to this Module Profile
    matching_role_profiles = [rp for rp, mp in ROLE_TO_MODULE_PROFILE_MAP.items() if mp == doc.name]

    # 1. Find users by module_profile
    users = set(frappe.get_all("User", filters={"module_profile": doc.name}, pluck="name"))

    # 2. Also find users who have the matching role profile (handles legacy users)
    if matching_role_profiles:
        users_by_role = frappe.get_all("User", filters={"role_profile_name": ["in", matching_role_profiles]}, pluck="name")
        users.update(users_by_role)

        if frappe.db.has_table("User Role Profile"):
            urp_users = frappe.get_all(
                "User Role Profile",
                filters={"role_profile": ["in", matching_role_profiles]},
                pluck="parent"
            )
            users.update(urp_users)

    if not users:
        return

    blocked = [row.module for row in doc.block_modules]

    updated_count = 0
    for user_name in users:
        if user_name in ["Administrator", "Guest"]:
            continue
        try:
            user = frappe.get_doc("User", user_name)
            user.module_profile = doc.name
            user.set("block_modules", [])
            for mod in blocked:
                user.append("block_modules", {"module": mod})
            user.flags.ignore_permissions = True
            user.flags.ignore_password_policy = True
            user.save()
            frappe.clear_cache(user=user_name)
            updated_count += 1
        except Exception as e:
            frappe.log_error(f"Failed to cascade module profile for {user_name}: {str(e)}")

    if updated_count:
        frappe.msgprint(f"Automatically synced module settings for {updated_count} user(s).", alert=True)


def sync_users_on_role_profile_change(doc, method=None):
    """
    Whenever a Role Profile is updated in Desk, automatically sync all users.
    """
    target_module_profile = ROLE_TO_MODULE_PROFILE_MAP.get(doc.name)
    if target_module_profile and frappe.db.exists("Module Profile", target_module_profile):
        mp = frappe.get_doc("Module Profile", target_module_profile)
        sync_users_on_module_profile_change(mp)


@frappe.whitelist()
def bulk_sync_all_users():
    """
    One-click helper: Syncs every single user in the entire bank to their
    correct Module Profile and blocked modules based on their assigned Role Profile.
    """
    total_updated = 0
    for role_profile, module_profile in ROLE_TO_MODULE_PROFILE_MAP.items():
        if frappe.db.exists("Module Profile", module_profile):
            mp = frappe.get_doc("Module Profile", module_profile)
            sync_users_on_module_profile_change(mp)
            total_updated += 1
    return f"Synced {total_updated} profile categories across all bank employees."
