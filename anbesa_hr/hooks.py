app_name = "anbesa_hr"
app_title = "anbesa_hr"
app_publisher = "Abreham"
app_description = "no"
app_email = "abshe2121@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
add_to_apps_screen = [
    {
        "name": "anbesa_hr",
        "logo": "/assets/anbesa_hr/logo/Main-Logo-scaled.png",
        "title": "Anbesa HRMS",
        "route": "/desk/employee-self-service",
    }
]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
app_include_css = "/assets/anbesa_hr/css/anbesa_hr.css"
# app_include_js = "/assets/anbesa_hr/js/anbesa_hr.js"

# include js, css files in header of web template
# web_include_css = "/assets/anbesa_hr/css/anbesa_hr.css"
# web_include_js = "/assets/anbesa_hr/js/anbesa_hr.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "anbesa_hr/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
page_js = {"organizational-chart" : "public/js/custom_org_chart.js"}

# include js in doctype views
# doctype_js = {"User" : "public/js/user.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "anbesa_hr/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
role_home_page = {
    "System Manager": "desk/anbesa-hr",
    "HR Manager": "desk/anbesa-hr",
    "HR Leave Officer": "desk/hr-leave-workspace",
    "HR Payroll Officer": "desk/hr-payroll-workspace",
    "HR User": "desk/anbesa-hr",
    "Leave Approver": "desk/manager-self-service",
    "Expense Approver": "desk/manager-self-service",
    "Employee Self Service": "desk/employee-self-service",
    "Employee": "desk/employee-self-service",
}

website_redirects = [
    {"source": r"/app/(.*)", "target": r"/desk/\1"},
    {"source": r"/app$", "target": r"/desk"},
]

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "anbesa_hr.utils.jinja_methods",
# 	"filters": "anbesa_hr.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "anbesa_hr.install.before_install"
# after_install = "anbesa_hr.install.after_install"
after_migrate = "anbesa_hr.setup.bootstrap_anbesa_bank"


# Uninstallation
# ------------

# before_uninstall = "anbesa_hr.uninstall.before_uninstall"
# after_uninstall = "anbesa_hr.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "anbesa_hr.utils.before_app_install"
# after_app_install = "anbesa_hr.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "anbesa_hr.utils.before_app_uninstall"
# after_app_uninstall = "anbesa_hr.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "anbesa_hr.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["anbesa_hr.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# } 

# doc_events = {
#     "User": {
#         "validate": "anbesa_hr.user_events.sync_user_module_profile"
#     },
#     "Module Profile": {
#         "on_update": "anbesa_hr.user_events.sync_users_on_module_profile_change"
#     },
#     "Role Profile": {
#         "on_update": "anbesa_hr.user_events.sync_users_on_role_profile_change"
#     }
# }
# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"anbesa_hr.tasks.all"
# 	],
# 	"daily": [
# 		"anbesa_hr.tasks.daily"
# 	],
# 	"hourly": [
# 		"anbesa_hr.tasks.hourly"
# 	],
# 	"weekly": [
# 		"anbesa_hr.tasks.weekly"
# 	],
# 	"monthly": [
# 		"anbesa_hr.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "anbesa_hr.install.before_tests"

# Overriding Methods
# ------------------------------

override_whitelisted_methods = {
    "frappe.apps.get_apps": "anbesa_hr.api.get_apps",
    "hrms.hr.page.organizational_chart.organizational_chart.get_children": "anbesa_hr.api.get_org_chart_children",
}

doc_events = {
    "User Permission": {
        "before_insert": "anbesa_hr.user_events.on_user_permission_update",
        "before_save": "anbesa_hr.user_events.on_user_permission_update",
    }
}
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "anbesa_hr.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["anbesa_hr.utils.before_request"]
# after_request = ["anbesa_hr.utils.after_request"]

# Job Events
# ----------
# before_job = ["anbesa_hr.utils.before_job"]
# after_job = ["anbesa_hr.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"anbesa_hr.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

extend_bootinfo = "anbesa_hr.boot.boot_session"

fixtures = [
    # 1. Automatically export ALL Salary Components (no manual name filters!)
    "Salary Component",

    # 2. Automatically export active/submitted Salary Structures only (never cancelled docstatus: 2)
    {
        "dt": "Salary Structure",
        "filters": [["docstatus", "!=", 2]],
    },

    # 3. Custom Fields added via Customize Form
    {
        "dt": "Custom Field",
        "filters": [
            ["dt", "in", ["Employee", "Salary Structure Assignment", "Payroll Entry"]]
        ]
    },

    # 4. Property Setters, Permissions, and Scripts
    {
        "dt": "Property Setter",
        "filters": [
            ["doc_type", "in", ["Employee", "Salary Structure Assignment", "Payroll Entry", "Workspace"]]
        ]
    },
    {
        "dt": "Custom DocPerm",
        "filters": [
            ["parent", "in", [
                "Salary Structure Assignment", "Payroll Entry", "Employee",
                "Leave Application", "Leave Allocation", "Attendance", "Expense Claim",
                "Attendance Request", "Compensatory Leave Request", "Leave Ledger Entry",
                "Salary Slip", "Salary Scale", "Salary Structure", "Salary Component"
            ]]
        ]
    },
    {
        "dt": "Client Script",
        "filters": [
            ["dt", "in", ["Employee", "Salary Structure Assignment"]]
        ]
    },
    {
        "dt": "Custom HTML Block",
        "filters": [
            ["name", "in", ["Anbesa Slogan Hero Banner", "Anbesa ESS Interactive Hub", "Anbesa MSS Command Hub"]]
        ]
    },
    {
        "dt": "Role",
        "filters": [
            ["name", "in", [
                "Employee Self Service", "Internal Auditor",
                "HR Leave Officer", "HR Payroll Officer", "HR Employee Officer",
                "HR Reporting Officer", "HR Administrator"
            ]]
        ]
    },
    {
        "dt": "Role Profile",
        "filters": [
            ["name", "in", [
                "ESS Profile", "MSS Profile", "HR Profile", "Auditor Profile",
                "HR Leave Officer Profile", "HR Payroll Officer Profile"
            ]]
        ]
    },
    {
        "dt": "Module Profile",
        "filters": [
            ["name", "in", ["ESS Module Profile", "MSS Module Profile", "HR Module Profile"]]
        ]
    },
    {
        "dt": "Workspace",
        "filters": [
            ["name", "in", [
                "Employee Self Service", "Manager Self Service", "Anbesa HR",
                "HR Leave Workspace", "HR Payroll Workspace"
            ]]
        ]
    },
    # Custom fields / UI changes
    {"dt": "Custom Field", "filters": [["dt", "in", ["Leave Application", "Leave Allocation", "Leave Policy"]]]},
    {"dt": "Property Setter", "filters": [["doc_type", "in", ["Leave Application", "Leave Allocation"]]]},
    
    # Leave Master / Setup Data
    "Leave Type",
    "Leave Period",
    "Leave Policy",
    "Holiday List"
]
