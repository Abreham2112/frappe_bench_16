import frappe

def on_user_permission_update(doc, method=None):
    """
    Ensure HR personnel are never locked to only their own Employee record across all doctypes.
    Their employee permission is strictly scoped to 'Salary Slip' so they can view the entire
    bank employee directory and organization chart while preserving confidential salary privacy.
    """
    if doc.allow == "Employee" and doc.apply_to_all_doctypes == 1:
        hr_roles = [
            "HR Leave Officer",
            "HR Payroll Officer",
            "HR Employee Officer",
            "HR Reporting Officer",
            "HR Administrator",
            "HR Manager",
            "HR User"
        ]
        user_roles = frappe.get_roles(doc.user)
        if any(r in user_roles or r.startswith("HR ") for r in user_roles):
            doc.apply_to_all_doctypes = 0
            doc.applicable_for = "Salary Slip"
