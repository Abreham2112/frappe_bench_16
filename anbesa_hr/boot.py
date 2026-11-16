import frappe

def boot_session(bootinfo):
    # 1. System Managers and HR Managers keep full standard sidebars
    roles = frappe.get_roles()
    if "System Manager" in roles or "HR Manager" in roles:
        return

    # 2. Extract modules the user is actually permitted to see
    allowed_modules = {
        w.get("module")
        for w in bootinfo.get("workspaces", {}).get("pages", [])
        if w.get("module")
    }

    # 3. Strip unpermitted module sidebars (Payroll, Recruitment, Performance, etc.)
    if bootinfo.get("module_sidebars"):
        bootinfo["module_sidebars"] = {
            mod: sidebar
            for mod, sidebar in bootinfo["module_sidebars"].items()
            if mod in allowed_modules
        }

    # 4. Hide raw 'hrms' / 'erpnext' from top app switcher
    if bootinfo.get("app_data"):
        bootinfo["app_data"] = [
            app for app in bootinfo["app_data"]
            if app.get("app_name") not in ("hrms", "erpnext")
        ]