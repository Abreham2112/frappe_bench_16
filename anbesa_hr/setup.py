import os
import json
import frappe

def bootstrap_anbesa_bank():
    """
    Automated Enterprise Configuration for Anbesa Bank.
    Runs automatically after every `bench migrate`.
    Idempotent, robust, and safe for team collaboration across dev, UAT, and prod.
    """
    try:
        # 1. Ensure Hero Banner Custom HTML Block is loaded
        _ensure_hero_banner()

        # 2. Ensure 'Anbesa HR' Workspace is published, prioritized, and formatted
        _ensure_anbesa_workspace()

        # 3. Ensure Persona Workspaces (HR Leave & HR Payroll Workspaces)
        _ensure_hr_workspaces()

        # 4. Configure Administrator Default Workspace
        _configure_workspace_and_sidebar()

        # 5. Enforce RBAC on Organizational Chart (Page access)
        _ensure_org_chart_rbac()

        frappe.db.commit()
        frappe.clear_cache()
        print("✓ [Anbesa Bank] Automated workspace and defaults successfully configured.")
    except Exception as e:
        frappe.log_error(f"Error in bootstrap_anbesa_bank: {str(e)}", "Anbesa Bootstrap")
        print(f"⚠ [Anbesa Bank] Bootstrap warning: {e}")

def _ensure_hero_banner():
    banner_name = "Anbesa Slogan Hero Banner"
    fixtures_path = frappe.get_app_path("anbesa_hr", "fixtures", "custom_html_block.json")
    if os.path.exists(fixtures_path):
        with open(fixtures_path, "r", encoding="utf-8") as f:
            blocks = json.load(f)
            for b in blocks:
                name = b.get("name", banner_name)
                if not frappe.db.exists("Custom HTML Block", name):
                    doc = frappe.get_doc(b)
                    doc.insert(ignore_permissions=True)
                else:
                    frappe.db.set_value("Custom HTML Block", name, "html", b.get("html"))

def _ensure_anbesa_workspace():
    # 1. Purge any UI customization override that wipes roles
    if frappe.db.exists("Custom Workspace", "Anbesa HR"):
        frappe.delete_doc("Custom Workspace", "Anbesa HR", ignore_permissions=True)

    # 2. Lock base workspace to HR and Admins only
    banner_name = "Anbesa Slogan Hero Banner"
    if frappe.db.exists("Workspace", "Anbesa HR"):
        ws = frappe.get_doc("Workspace", "Anbesa HR")
        ws.public = 1
        ws.is_hidden = 0
        ws.sequence_id = 0.1
        ws.title = "Anbesa HR"

        allowed_roles = [
            "HR Manager", "System Manager"
        ]
        ws.set("roles", [])
        for r in allowed_roles:
            ws.append("roles", {"role": r})

        # Ensure Hero Banner is the first block in content
        try:
            content_blocks = json.loads(ws.content or "[]")
            if not any(b.get("data", {}).get("custom_block_name") == banner_name for b in content_blocks):
                content_blocks.insert(0, {
                    "type": "custom_block",
                    "data": {"custom_block_name": banner_name, "col": 12}
                })
                ws.content = json.dumps(content_blocks)
                ws.custom_blocks = [{"custom_block_name": banner_name}]
        except Exception:
            pass

        ws.save(ignore_permissions=True)

def _ensure_hr_workspaces():
    """
    Ensures HR Leave Workspace and HR Payroll Workspace are properly configured,
    non-standard (module=anbesa_hr, standard=0 to prevent orphan deletion during migrate),
    and strictly restricted to their designated personas.
    """
    fixtures_path = frappe.get_app_path("anbesa_hr", "fixtures", "workspace.json")
    if os.path.exists(fixtures_path):
        with open(fixtures_path, "r", encoding="utf-8") as f:
            workspaces = json.load(f)
        for ws_data in workspaces:
            name = ws_data.get("name")
            if name in ["HR Leave Workspace", "HR Payroll Workspace"]:
                target_roles = (
                    ["HR Leave Officer", "HR Manager", "System Manager"]
                    if name == "HR Leave Workspace"
                    else ["HR Payroll Officer", "HR Manager", "System Manager"]
                )
                if not frappe.db.exists("Workspace", name):
                    ws_data["module"] = "anbesa_hr"
                    ws_data["standard"] = 0
                    ws_data["public"] = 1
                    ws_data["is_hidden"] = 0
                    ws_data["roles"] = [{"role": r} for r in target_roles]
                    doc = frappe.get_doc(ws_data)
                    doc.insert(ignore_permissions=True)
                else:
                    doc = frappe.get_doc("Workspace", name)
                    doc.module = "anbesa_hr"
                    doc.standard = 0
                    doc.public = 1
                    doc.is_hidden = 0
                    doc.set("roles", [])
                    for r in target_roles:
                        doc.append("roles", {"role": r})
                    doc.save(ignore_permissions=True)

def _configure_workspace_and_sidebar():
    # Set Administrator default workspace
    if frappe.db.exists("User", "Administrator"):
        frappe.db.set_value("User", "Administrator", "default_workspace", "Anbesa HR", update_modified=False)

def _ensure_org_chart_rbac():
    """
    Enforces Enterprise RBAC on Organizational Chart:
    Restricts the global 'organizational-chart' Page in MariaDB strictly to HR & System Manager.
    Removes Employee and Employee Self Service roles.
    """
    if frappe.db.exists("Page", "organizational-chart"):
        page = frappe.get_doc("Page", "organizational-chart")
        allowed_roles = [
            "HR Manager", "HR User", "System Manager", "Internal Auditor",
            "HR Leave Officer", "HR Payroll Officer", "HR Employee Officer"
        ]
        page.set("roles", [])
        for role in allowed_roles:
            page.append("roles", {"role": role})
        page.save(ignore_permissions=True)
