const ROLE_TO_MODULE_PROFILE_MAP = {
	"ESS Profile": "ESS Module Profile",
	"MSS Profile": "MSS Module Profile",
	"HR Profile": "HR Module Profile",
};

function auto_sync_module_profile(frm) {
         let user_roles = (frm.doc.roles || []).map(r => r.role);
if (frm.doc.name === "Administrator" || user_roles.includes("System Manager") || frappe.user_roles.includes("System Manager")) {
    return;
}
	let assigned_profiles = [];
	if (frm.doc.role_profile_name) {
		assigned_profiles.push(frm.doc.role_profile_name);
	}
	if (frm.doc.role_profiles) {
		frm.doc.role_profiles.forEach((r) => {
			if (r.role_profile) assigned_profiles.push(r.role_profile);
		});
	}

	let target = null;
	for (let rp of assigned_profiles) {
		if (ROLE_TO_MODULE_PROFILE_MAP[rp]) {
			target = ROLE_TO_MODULE_PROFILE_MAP[rp];
			break;
		}
	}

	// Fallback: If roles were assigned directly without a Role Profile
	if (!target && frm.doc.roles) {
		let user_roles = frm.doc.roles.map((r) => r.role);
		if (user_roles.includes("HR Manager") || user_roles.includes("HR User")) {
			target = "HR Module Profile";
		} else if (user_roles.includes("Leave Approver") || user_roles.includes("Expense Approver")) {
			target = "MSS Module Profile";
		} else if (user_roles.includes("Employee")) {
			target = "ESS Module Profile";
		}
	}

	if (target && frm.doc.module_profile !== target) {
		frm.set_value("module_profile", target).then(() => {
			frm.trigger("module_profile");
		});
	} else if (!target && !assigned_profiles.length && frm.doc.module_profile) {
		frm.set_value("module_profile", "").then(() => {
			frm.set_value("block_modules", []);
			if (frm.module_editor) {
				frm.module_editor.show();
			}
		});
	}
}

frappe.ui.form.on("User", {
	role_profile_name: function (frm) {
		auto_sync_module_profile(frm);
	},
	role_profiles: function (frm) {
		auto_sync_module_profile(frm);
	},
	validate: function (frm) {
		auto_sync_module_profile(frm);
	},
});

frappe.ui.form.on("User Role Profile", {
	role_profiles_add: function (frm) {
		auto_sync_module_profile(frm);
	},
	role_profiles_remove: function (frm) {
		auto_sync_module_profile(frm);
	},
});
