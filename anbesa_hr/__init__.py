__version__ = "0.0.1"

import frappe

def patch_app_permissions():
	"""Only show ERPNext and HRMS to authorized operations staff, hiding them from ESS employees."""
	try:
		import erpnext
		import hrms.hr.utils

		def custom_erpnext_permission():
			if frappe.session.user == "Administrator":
				return True
			user_roles = set(frappe.get_roles())
			erp_roles = {
				"System Manager",
				"Accounts User",
				"Accounts Manager",
				"Stock User",
				"Stock Manager",
				"Sales User",
				"Purchase User",
			}
			return bool(user_roles & erp_roles)

		def custom_hrms_permission():
			if frappe.session.user == "Administrator":
				return True
			user_roles = set(frappe.get_roles())
			hr_admin_roles = {"System Manager", "HR User", "HR Manager"}
			return bool(user_roles & hr_admin_roles)

		# Override standard loose permissions
		erpnext.check_app_permission = custom_erpnext_permission
		hrms.hr.utils.check_app_permission = custom_hrms_permission
	except Exception:
		pass

patch_app_permissions()