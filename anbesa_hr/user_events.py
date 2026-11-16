import frappe

def on_user_permission_update(doc, method=None):
    """
    Ensure banking personas have appropriate User Permission scoping so they
    are never locked to only their own Employee record across all doctypes.
    - HR Leave Officer: scoped to 'Salary Slip' (cannot see other staff's salary slips,
      but can view all employees for leave management and org hierarchy).
    - HR Payroll Officer: scoped to 'Leave Application' (cannot view/manage other staff's leaves,
      but can view all employees for salary structures, payroll runs, and org hierarchy).
    - HR Manager / System Manager: unconstrained bank-wide governance.
    """
    if doc.allow == "Employee" and doc.apply_to_all_doctypes == 1:
        user_roles = frappe.get_roles(doc.user)

        if "HR Manager" in user_roles or "System Manager" in user_roles or "Administrator" in user_roles:
            doc.apply_to_all_doctypes = 0
            doc.applicable_for = None
        elif "HR Leave Officer" in user_roles:
            doc.apply_to_all_doctypes = 0
            doc.applicable_for = "Salary Slip"
        elif "HR Payroll Officer" in user_roles:
            doc.apply_to_all_doctypes = 0
            doc.applicable_for = "Leave Application"
        elif any(r.startswith("HR ") for r in user_roles):
            doc.apply_to_all_doctypes = 0
            doc.applicable_for = "Salary Slip"
