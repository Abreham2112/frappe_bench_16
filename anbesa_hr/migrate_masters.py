import csv, os, frappe

def import_all():
    print("Starting Bank Foundation Migration...")

    # 1. Import Branches (284 Branches)
    branch_file = os.path.expanduser("~/extracted_data/branches.csv")
    if os.path.exists(branch_file):
        with open(branch_file, encoding="utf-8") as f:
            count = 0
            for row in csv.DictReader(f):
                name = row.get("UnitName", "").strip()
                if name and not frappe.db.exists("Branch", name):
                    try:
                        frappe.get_doc({"doctype": "Branch", "branch": name}).insert(ignore_permissions=True)
                        count += 1
                    except frappe.DuplicateEntryError:
                        pass
        frappe.db.commit()
        print(f"✓ Imported {count} new Branches")

    # 2. Import Departments (48 Departments)
    dept_file = os.path.expanduser("~/extracted_data/departments.csv")
    if os.path.exists(dept_file):
        with open(dept_file, encoding="utf-8") as f:
            count = 0
            for row in csv.DictReader(f):
                name = row.get("UnitName", "").strip()
                if not name:
                    continue
                # Check both by name and department_name (to account for '- AB' suffix)
                if not frappe.db.exists("Department", {"department_name": name}) and not frappe.db.exists("Department", name):
                    try:
                        frappe.get_doc({"doctype": "Department", "department_name": name}).insert(ignore_permissions=True)
                        count += 1
                    except frappe.DuplicateEntryError:
                        pass
        frappe.db.commit()
        print(f"✓ Imported {count} new Departments")

    # 3. Import Designations (320 Job Titles)
    desig_file = os.path.expanduser("~/extracted_data/designations.csv")
    if os.path.exists(desig_file):
        with open(desig_file, encoding="utf-8") as f:
            count = 0
            for row in csv.DictReader(f):
                title = row.get("JobTitle", "").strip()
                if not title:
                    continue
                if not frappe.db.exists("Designation", {"designation_name": title}) and not frappe.db.exists("Designation", title):
                    try:
                        frappe.get_doc({"doctype": "Designation", "designation_name": title}).insert(ignore_permissions=True)
                        count += 1
                    except frappe.DuplicateEntryError:
                        pass
        frappe.db.commit()
        print(f"✓ Imported {count} new Designations")

    print("\n🎉 Bank Foundation Migration Finished Successfully!")
