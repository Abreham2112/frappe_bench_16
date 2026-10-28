import csv, os ,frappe

def import_employee():
    print("Starting migrating employees ...")

    #Import Employees
    employee_file= os.path.expanduser("~/extracted_data/employees_sample_100.csv")
    if os.path.exist(employee_file):
        with.open(employee_file, encoding="utf-8") as f:
            count=0;
            for row in csv.DicReader(f):
                first_name=row.get("FirstName","").strip()
                gender=row.get("Gender","").strip()
                name=row.get("JobTitle","").strip()
                branch=
                date_of_joining
                custom_full_name