import frappe

# Central Map: Role Profile -> Module Profile
ROLE_TO_MODULE_PROFILE_MAP = {
    "ESS Profile": "ESS Module Profile",
    "MSS Profile": "MSS Module Profile",
    "HR Profile": "HR Module Profile",
    "Auditor Profile": "HR Module Profile",  # Internal Auditor gets HR/Payroll reports visibility
}

def sync_user_module_profile(doc, method=None):
    """
    Automatically applies the mapped Module Profile and copies blocked modules
    whenever a Role Profile is assigned to a User.
    Supports both single link (role_profile_name) and v16 multi-select (role_profiles).
    """
    user_roles = [r.role for r in getattr(doc, "roles", []) if getattr(r, "role", None)]
    if doc.name == "Administrator" or "System Manager" in user_roles:
        return

    assigned_profiles = []
    if getattr(doc, "role_profile_name", None):
        assigned_profiles.append(doc.role_profile_name)
    if getattr(doc, "role_profiles", None):
        for row in doc.role_profiles:
            if getattr(row, "role_profile", None):
                assigned_profiles.append(row.role_profile)

    target_module_profile = None
    for rp in assigned_profiles:
        if rp in ROLE_TO_MODULE_PROFILE_MAP:
            target_module_profile = ROLE_TO_MODULE_PROFILE_MAP[rp]
            break

    # Fallback: If roles were assigned directly without a Role Profile
    if not target_module_profile and getattr(doc, "roles", None):
        user_roles = [r.role for r in doc.roles if getattr(r, "role", None)]
        if "HR Manager" in user_roles or "HR User" in user_roles or "Internal Auditor" in user_roles:
            target_module_profile = "HR Module Profile"
        elif "Leave Approver" in user_roles or "Expense Approver" in user_roles:
            target_module_profile = "MSS Module Profile"
        elif "Employee" in user_roles and len(user_roles) <= 3:
            target_module_profile = "ESS Module Profile"

    # Apply the module profile and copy blocked modules
    if target_module_profile:
        doc.module_profile = target_module_profile
        if frappe.db.exists("Module Profile", target_module_profile):
            mp = frappe.get_doc("Module Profile", target_module_profile)
            doc.set("block_modules", [])
            for row in mp.block_modules:
                doc.append("block_modules", {"module": row.module})

def sync_users_on_module_profile_change(doc, method=None):
    """Sync all users when a Module Profile is updated"""
    users = frappe.get_all("User", filters={"module_profile": doc.name})
    for u in users:
        user_doc = frappe.get_doc("User", u.name)
        user_doc.set("block_modules", [])
        for row in doc.block_modules:
            user_doc.append("block_modules", {"module": row.module})
        user_doc.save(ignore_permissions=True)

def sync_users_on_role_profile_change(doc, method=None):
    """Sync all users when a Role Profile is updated"""
    users = frappe.get_all("User", filters={"role_profile_name": doc.name})
    for u in users:
        user_doc = frappe.get_doc("User", u.name)
        sync_user_module_profile(user_doc)
        user_doc.save(ignore_permissions=True)
