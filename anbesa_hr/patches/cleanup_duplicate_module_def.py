import frappe

def execute():
	"""Delete duplicate/ghost 'Anbesa Hr' Module Def if it exists."""
	if frappe.db.exists("Module Def", "Anbesa Hr"):
		frappe.db.delete("Module Def", {"name": "Anbesa Hr"})
		frappe.clear_cache()
