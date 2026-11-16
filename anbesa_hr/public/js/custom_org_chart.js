// Custom HR Global Organization Chart Enhancements for Anbesa Bank
(function () {
	let standard_on_page_load = frappe.pages["organizational-chart"]
		? frappe.pages["organizational-chart"].on_page_load
		: null;

	frappe.pages["organizational-chart"].on_page_load = function (wrapper) {
		if (standard_on_page_load) {
			standard_on_page_load(wrapper);
		}

		let page = wrapper.page;

		// Security Check: Only HR / System Manager can access the global org chart
		let roles = (frappe.boot && frappe.boot.user && frappe.boot.user.roles) || frappe.user_roles || [];
		let is_hr = roles.some(r => r.startsWith("HR ") || ["System Manager", "Internal Auditor", "HR User", "HR Manager"].includes(r));

		if (!is_hr) {
			frappe.msgprint({
				title: __("Access Restricted"),
				message: __(
					"The full bank organizational chart is restricted to HR and Executive leadership.",
				),
				indicator: "red",
			});
			frappe.set_route("employee-self-service");
			return;
		}

		// Add standard Frappe inner toolbar buttons with properly injected icons
		$(wrapper).on("show", function () {
			setTimeout(function () {
				if (page.main.find(".anbesa-chart-actions-added").length) return;
				page.main.addClass("anbesa-chart-actions-added");

				// 1. Select Staff Button
				let $jump_btn = page.add_inner_button(__("Select Staff (የሰራተኛ ምርጫ)"), function () {
					let d = new frappe.ui.Dialog({
						title: __("Select Staff Member (የሰራተኛ ምርጫ)"),
						fields: [
							{
								fieldtype: "Link",
								options: "Employee",
								fieldname: "employee",
								label: __("Select Staff Member"),
								reqd: 1,
							},
						],
						primary_action_label: __("View Reporting Hierarchy"),
						primary_action: function () {
							let emp = d.get_value("employee");
							if (emp) {
								d.hide();
								if (window.open_role_aware_org_chart) {
									window.open_role_aware_org_chart(emp);
								} else {
									frappe.set_route("employee", emp);
								}
							}
						},
					});
					d.show();
				});
				$jump_btn.prepend(
					'<i class="fa fa-search" style="color: #C59B27; margin-right: 6px;"></i>',
				);

				// 2. Filter Branch Button
				let $branch_btn = page.add_inner_button(__("Filter Branch (ቅርንጫፍ)"), function () {
					let d = new frappe.ui.Dialog({
						title: __("Filter Tree by Branch (በቅርንጫፍ አጣራ)"),
						fields: [
							{
								fieldtype: "Link",
								options: "Branch",
								fieldname: "branch",
								label: __("Select Branch"),
							},
						],
						primary_action_label: __("Highlight Staff"),
						primary_action: function () {
							let b = d.get_value("branch");
							d.hide();
							if (b) {
								$(".node-card").each(function () {
									let text = $(this).text();
									if (text.includes(b)) {
										$(this).css({
											border: "2.5px solid #C59B27",
											opacity: "1",
										});
									} else {
										$(this).css({ border: "", opacity: "0.35" });
									}
								});
								frappe.show_alert({
									message: __("Highlighting staff in branch: ") + b,
									indicator: "orange",
								});
							} else {
								$(".node-card").css({ border: "", opacity: "1" });
							}
						},
					});
					d.show();
				});
				$branch_btn.prepend(
					'<i class="fa fa-building-o" style="color: #C59B27; margin-right: 6px;"></i>',
				);
			}, 300);
		});
	};
})();
