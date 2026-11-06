const ROLE_TO_MODULE_PROFILE_MAP = {
	"ESS Profile": "ESS Module Profile",
	"MSS Profile": "MSS Module Profile",
	"HR Profile": "HR Module Profile",
};

frappe.ui.form.on("User", {
	role_profile_name: function (frm) {
		const target_module_profile = ROLE_TO_MODULE_PROFILE_MAP[frm.doc.role_profile_name];

		if (target_module_profile) {
			frm.set_value("module_profile", target_module_profile).then(() => {
				frm.trigger("module_profile"); // Auto-fetches and checks/unchecks the checkboxes live
			});
		} else if (!frm.doc.role_profile_name) {
			frm.set_value("module_profile", "").then(() => {
				frm.set_value("block_modules", []);
				if (frm.module_editor) {
					frm.module_editor.show();
				}
			});
		}
	},
});
