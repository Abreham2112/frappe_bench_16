import frappe

def create_mock_employees():
    """
    Creates 5 fictional Lion International Bank employees for payroll testing.
    Idempotent: Safe to run multiple times without creating duplicates.
    """
    # 1. Dynamically get whatever company you created during the Setup Wizard
    companies = frappe.get_all("Company", limit=1)
    if not companies:
        print("❌ No company found! Please complete the Setup Wizard first.")
        return
    company = companies[0].name
    print(f"🏢 Linking employees to: {company}")

    # 2. Define the 5 mixed personas
    mock_staff = [
        {
            "first_name": "Tewodros",
            "last_name": "Assefa",
            "custom_full_nameamharic": "ቴዎድሮስ አሰፋ",
            "gender": "Male",
            "designation": "Branch Manager",
            "date_of_joining": "2020-01-15",
            "date_of_birth": "1988-04-12",
        },
        {
            "first_name": "Hiwot",
            "last_name": "Tesfaye",
            "custom_full_nameamharic": "ህይወት ተስፋዬ",
            "gender": "Female",
            "designation": "Senior Cashier",
            "date_of_joining": "2022-03-01",
            "date_of_birth": "1994-09-20",
        },
        {
            "first_name": "Berhanu",
            "last_name": "Desta",
            "custom_full_nameamharic": "ብርሃኑ ደስታ",
            "gender": "Male",
            "designation": "Driver",
            "date_of_joining": "2021-06-10",
            "date_of_birth": "1985-11-05",
        },
        {
            "first_name": "Tariku",
            "last_name": "Mengistu",
            "custom_full_nameamharic": "ታሪኩ መንግስቱ",
            "gender": "Male",
            "designation": "Operations Officer",
            "date_of_joining": "2019-11-20",
            "date_of_birth": "1990-02-18",
        },
        {
            "first_name": "Marta",
            "last_name": "Hailu",
            "custom_full_nameamharic": "ማርታ ሀይሉ",
            "gender": "Female",
            "designation": "Customer Service Officer",
            "date_of_joining": "2023-09-01",
            "date_of_birth": "1998-07-25",
        },
    ]

    # 3. Create or skip each employee
    for staff in mock_staff:
        # Check if designation exists; if not, create it
        if staff.get("designation") and not frappe.db.exists("Designation", staff["designation"]):
            frappe.get_doc({"doctype": "Designation", "designation_name": staff["designation"]}).insert(ignore_permissions=True)

        # Check if employee already exists
        exists = frappe.db.get_value(
            "Employee", 
            {"first_name": staff["first_name"], "last_name": staff["last_name"]}, 
            "name"
        )
        if exists:
            print(f"• {staff['first_name']} {staff['last_name']} already exists ({exists})")
            continue

        emp = frappe.new_doc("Employee")
        emp.update(staff)
        emp.company = company
        emp.status = "Active"
        emp.flags.ignore_mandatory = True
        emp.insert(ignore_permissions=True)
        print(f"✓ Created: {emp.first_name} {emp.last_name} ({emp.name}) - {emp.designation}")

    frappe.db.commit()
    print("\n🎉 All 5 mock employees created successfully!")