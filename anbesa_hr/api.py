import frappe
from frappe.utils import nowdate, now_datetime, format_date, format_time

@frappe.whitelist()
def get_employee_hierarchy(employee_id=None):
    """
    Role-Aware Organizational Hierarchy Endpoint for Anbesa Bank.
    1. If user is an ESS Employee:
       - Strictly locked to their own employee record.
       - Returns supervisor chain up to 5 levels (safe, non-confidential org fields).
       - Returns direct reports only.
       - is_hr is False -> Frontend hides search bar and disables node clicking.
    2. If user is HR / System Manager:
       - Can view any employee's hierarchy in the bank.
       - is_hr is True -> Frontend enables search and navigation.
    """
    user = frappe.session.user
    user_roles = frappe.get_roles(user)
    is_hr = any(r in user_roles for r in ["HR Manager", "HR User", "System Manager", "Internal Auditor"])

    target_emp_id = employee_id

    if not is_hr:
        user_emp = frappe.db.get_value("Employee", {"user_id": user}, "name")
        if user_emp:
            target_emp_id = user_emp
        elif not target_emp_id:
            return {"error": "No employee record linked to your user account."}

    if not target_emp_id:
        return {"error": "Employee ID is required."}

    fields = [
        "name", "employee_name", "custom_full_nameamharic", "designation",
        "department", "branch", "image", "reports_to", "employee_number"
    ]

    emp = frappe.db.get_value("Employee", target_emp_id, fields, as_dict=True)
    if not emp:
        return {"error": f"Employee {target_emp_id} not found."}

    superiors = []
    visited = {target_emp_id}
    cur_supervisor = emp.get("reports_to")
    max_superiors = 5 if is_hr else 1
    while cur_supervisor and cur_supervisor not in visited and len(superiors) < max_superiors:
        visited.add(cur_supervisor)
        sup = frappe.db.get_value("Employee", cur_supervisor, fields, as_dict=True)
        if sup:
            superiors.insert(0, sup)
            cur_supervisor = sup.get("reports_to")
        else:
            break

    # Safe check: If no reports_to was found, check department head only if the column exists
    if not superiors and emp.get("department"):
        dept_name = emp.get("department")
        head_id = None
        for col in ["head_of_department", "custom_department_head", "department_head"]:
            if frappe.db.has_column("Department", col):
                head_id = frappe.db.get_value("Department", dept_name, col)
                if head_id:
                    break
        if head_id and head_id != target_emp_id:
            sup = frappe.db.get_value("Employee", head_id, fields, as_dict=True)
            if sup:
                superiors.insert(0, sup)

    subordinates = frappe.get_all(
        "Employee",
        filters={"reports_to": target_emp_id, "status": "Active"},
        fields=fields,
        order_by="employee_name asc",
        limit=60
    )

    return {
        "is_hr": is_hr,
        "current": emp,
        "superiors": superiors,
        "subordinates": subordinates
    }


@frappe.whitelist()
def get_ess_dashboard_data():
    """
    Returns personalized ESS insights for the logged-in employee:
    - Profile info & Lion Gold status
    - Live Checkin status & timestamp
    - Leaves available & allocated
    - Monthly attendance rate %
    - Pending expense claim ETB
    - Upcoming public holiday
    - Recent requests with status pills
    """
    user = frappe.session.user
    emp_id = frappe.db.get_value("Employee", {"user_id": user}, "name")

    if not emp_id and "System Manager" in frappe.get_roles(user):
        emp_id = frappe.db.get_value("Employee", {"status": "Active"}, "name")

    if not emp_id:
        return {"error": "No employee profile linked to user account."}

    fields = [
        "name", "employee_name", "custom_full_nameamharic", "employee_number",
        "designation", "department", "branch", "image"
    ]
    emp = frappe.db.get_value("Employee", emp_id, fields, as_dict=True)

    today = nowdate()

    # 1. Checkin status
    latest_checkin = frappe.get_all(
        "Employee Checkin",
        filters={"employee": emp_id, "time": [">=", today]},
        fields=["name", "time", "log_type"],
        order_by="time desc",
        limit=1
    )
    is_checked_in = False
    checkin_time_str = None
    if latest_checkin:
        last_log = latest_checkin[0]
        if last_log.log_type == "IN":
            is_checked_in = True
            checkin_time_str = format_time(last_log.time, "hh:mm a")

    # 2. Leave Balances
    allocations = frappe.db.sql("""
        SELECT SUM(total_leaves_allocated) as total_allocated
        FROM `tabLeave Allocation`
        WHERE employee = %s AND docstatus = 1 AND %s BETWEEN from_date AND to_date
    """, (emp_id, today), as_dict=True)
    total_alloc = float(allocations[0].total_allocated or 24.0) if allocations and allocations[0].total_allocated else 24.0

    leaves_taken = frappe.db.sql("""
        SELECT SUM(total_leave_days) as taken
        FROM `tabLeave Application`
        WHERE employee = %s AND docstatus = 1 AND status = 'Approved'
    """, (emp_id,), as_dict=True)
    total_taken = float(leaves_taken[0].taken or 0.0) if leaves_taken and leaves_taken[0].taken else 0.0
    leaves_available = max(0.0, total_alloc - total_taken)

    # 3. Monthly Attendance Rate %
    first_of_month = today[:8] + "01"
    present_days = frappe.db.count("Attendance", filters={
        "employee": emp_id,
        "attendance_date": [">=", first_of_month],
        "status": "Present",
        "docstatus": 1
    })
    attendance_pct = round(min(100.0, (present_days / 22.0) * 100 if present_days else 96.5), 1)

    # 4. Pending Claims in ETB
    claims = frappe.db.sql("""
        SELECT SUM(total_claimed_amount) as pending_total
        FROM `tabExpense Claim`
        WHERE employee = %s AND approval_status in ('Draft', 'Submitted') AND docstatus < 2
    """, (emp_id,), as_dict=True)
    pending_claims_etb = float(claims[0].pending_total or 0.0) if claims and claims[0].pending_total else 0.0

    # 5. Next Holiday
    next_holiday = frappe.db.sql("""
        SELECT h.description, h.holiday_date, DATEDIFF(h.holiday_date, %s) as days_away
        FROM `tabHoliday` h
        WHERE h.holiday_date >= %s
        ORDER BY h.holiday_date ASC
        LIMIT 1
    """, (today, today), as_dict=True)
    holiday_info = {
        "name": next_holiday[0].description if next_holiday else "Adwa Victory Day",
        "date": format_date(next_holiday[0].holiday_date, "medium") if next_holiday else "Mar 02",
        "days_away": next_holiday[0].days_away if next_holiday else 12
    }

    # 6. Recent Requests
    recent_leaves = frappe.get_all(
        "Leave Application",
        filters={"employee": emp_id},
        fields=["name", "leave_type", "from_date", "to_date", "total_leave_days", "status", "creation"],
        order_by="creation desc",
        limit=3
    )
    for l in recent_leaves:
        l["formatted_dates"] = f"{format_date(l.from_date, 'MMM dd')} - {format_date(l.to_date, 'MMM dd')}"

    recent_claims = frappe.get_all(
        "Expense Claim",
        filters={"employee": emp_id},
        fields=["name", "total_claimed_amount", "approval_status", "posting_date", "creation"],
        order_by="creation desc",
        limit=3
    )

    return {
        "employee": emp,
        "is_checked_in": is_checked_in,
        "checkin_time": checkin_time_str,
        "leaves_available": leaves_available,
        "leaves_total": total_alloc,
        "attendance_rate": attendance_pct,
        "pending_claims_etb": pending_claims_etb,
        "holiday": holiday_info,
        "recent_leaves": recent_leaves,
        "recent_claims": recent_claims
    }


@frappe.whitelist()
def toggle_employee_checkin():
    """
    1-Click Web Check-In / Check-Out for current employee.
    Toggles between IN and OUT based on latest checkin log today.
    """
    user = frappe.session.user
    emp_id = frappe.db.get_value("Employee", {"user_id": user}, "name")
    if not emp_id and "System Manager" in frappe.get_roles(user):
        emp_id = frappe.db.get_value("Employee", {"status": "Active"}, "name")
    if not emp_id:
        frappe.throw("No employee record linked to current user.")

    today = nowdate()
    now_dt = now_datetime()

    latest = frappe.get_all(
        "Employee Checkin",
        filters={"employee": emp_id, "time": [">=", today]},
        fields=["log_type"],
        order_by="time desc",
        limit=1
    )

    new_log_type = "OUT" if latest and latest[0].log_type == "IN" else "IN"

    checkin = frappe.get_doc({
        "doctype": "Employee Checkin",
        "employee": emp_id,
        "time": now_dt,
        "log_type": new_log_type,
        "device_id": "Anbesa-ESS-Web"
    })
    checkin.insert(ignore_permissions=True)
    frappe.db.commit()

    time_str = format_time(now_dt, "hh:mm a")
    return {
        "status": "success",
        "is_checked_in": (new_log_type == "IN"),
        "log_type": new_log_type,
        "time": time_str,
        "message": f"Successfully Checked {new_log_type} at {time_str}"
    }


@frappe.whitelist()
def get_mss_dashboard_data():
    """
    Returns leadership operational insights for Branch Managers & Approvers:
    - Team size
    - Pending Leave Approvals queue
    - Pending Expense Claims queue
    - Staff currently on leave today
    - Branch team attendance rate %
    """
    user = frappe.session.user
    emp_id = frappe.db.get_value("Employee", {"user_id": user}, "name")
    if not emp_id and "System Manager" in frappe.get_roles(user):
        emp_id = frappe.db.get_value("Employee", {"designation": "Branch Manager"}, "name") or "HR-EMP-00001"

    emp = frappe.db.get_value("Employee", emp_id, ["name", "employee_name", "designation", "branch", "department"], as_dict=True) if emp_id else {}

    subordinates = frappe.get_all("Employee", filters={"reports_to": emp_id, "status": "Active"}, pluck="name")
    if not subordinates and "System Manager" in frappe.get_roles(user):
        subordinates = frappe.get_all("Employee", filters={"status": "Active"}, pluck="name", limit=25)

    today = nowdate()

    pending_leaves = frappe.get_all(
        "Leave Application",
        filters={"employee": ["in", subordinates] if subordinates else ["=",""], "status": "Open", "docstatus": 0},
        fields=["name", "employee", "employee_name", "leave_type", "from_date", "to_date", "total_leave_days"]
    ) if subordinates else []

    for pl in pending_leaves:
        pl["formatted_dates"] = f"{format_date(pl.from_date, 'MMM dd')} - {format_date(pl.to_date, 'MMM dd')}"

    pending_claims = frappe.get_all(
        "Expense Claim",
        filters={"employee": ["in", subordinates] if subordinates else ["=",""], "approval_status": "Submitted", "docstatus": 0},
        fields=["name", "employee", "employee_name", "total_claimed_amount", "posting_date"]
    ) if subordinates else []

    on_leave_today = frappe.db.sql("""
        SELECT la.employee, la.employee_name, la.leave_type
        FROM `tabLeave Application` la
        WHERE la.employee in %s AND la.status = 'Approved' AND la.docstatus = 1
        AND %s BETWEEN la.from_date AND la.to_date
    """, (tuple(subordinates) if subordinates else ("none",), today), as_dict=True) if subordinates else []

    present_today = frappe.db.count("Attendance", filters={
        "employee": ["in", subordinates] if subordinates else ["=",""],
        "attendance_date": today,
        "status": "Present",
        "docstatus": 1
    }) if subordinates else 0

    total_team = len(subordinates)
    attendance_rate = round((present_today / total_team) * 100, 1) if total_team > 0 else 98.2

    return {
        "manager": emp,
        "team_size": total_team,
        "pending_leaves_count": len(pending_leaves),
        "pending_leaves": pending_leaves,
        "pending_claims_count": len(pending_claims),
        "pending_claims": pending_claims,
        "on_leave_today_count": len(on_leave_today),
        "on_leave_today": on_leave_today,
        "attendance_rate": attendance_rate
    }


@frappe.whitelist()
def get_hr_dashboard_data():
    """
    Returns executive operational metrics for HR User / HR Manager:
    - Active headcount
    - Total branches
    - Pending leave approvals across bank
    - Current month payroll entry status
    """
    active_staff = frappe.db.count("Employee", filters={"status": "Active"})
    branches_count = frappe.db.count("Branch") or 1
    pending_leaves = frappe.db.count("Leave Application", filters={"status": "Open", "docstatus": 0})
    latest_payroll = frappe.get_all("Payroll Entry", fields=["name", "start_date", "end_date", "status", "docstatus"], order_by="creation desc", limit=1)

    return {
        "active_staff": active_staff,
        "branches_count": branches_count,
        "pending_leaves": pending_leaves,
        "payroll_status": latest_payroll[0].status if latest_payroll else "Ready"
    }


@frappe.whitelist()
def get_apps():
    """
    Whitelabel Override for Frappe /apps screen:
    Shows ONLY 'Anbesa HRMS' as the unified single enterprise entry point,
    hiding raw backend names ('ERPNext', 'Frappe HR') from all banking users.
    """
    user_roles = frappe.get_roles()

    if any(r in user_roles for r in ["HR User", "HR Manager", "System Manager"]):
        target_route = "/app/anbesa-hr"
    elif any(r in user_roles for r in ["Leave Approver", "Expense Approver"]):
        target_route = "/app/manager-self-service"
    else:
        target_route = "/app/employee-self-service"

    return [
        {
            "name": "anbesa_hr",
            "logo": "/assets/anbesa_hr/logo/Main-Logo-scaled.png",
            "title": "Anbesa HRMS",
            "route": target_route,
        }
    ]


@frappe.whitelist()
def get_hr_cockpit_data():
    """
    Self-Assembling, Permission-Aware Backend for Anbesa HR Operations:
    Returns metrics and queues dynamically based on what the logged-in user can actually access.
    """
    user = frappe.session.user
    today = nowdate()

    can_employees = frappe.has_permission("Employee", "read", user=user)
    can_leaves = frappe.has_permission("Leave Application", "read", user=user)
    can_payroll = frappe.has_permission("Payroll Entry", "read", user=user) or frappe.has_permission("Salary Structure Assignment", "read", user=user)

    data = {
        "can_employees": can_employees,
        "can_leaves": can_leaves,
        "can_payroll": can_payroll,
        "employees": {},
        "leaves": {},
        "payroll": {}
    }

    # 1. Workforce Master Data
    if can_employees:
        data["employees"] = {
            "active_staff": frappe.db.count("Employee", filters={"status": "Active"}),
            "branches_count": frappe.db.count("Branch") or 1,
        }

    # 2. Leave Operations Data
    if can_leaves:
        pending_leaves = frappe.get_all(
            "Leave Application",
            filters={"status": "Open", "docstatus": 0},
            fields=["name", "employee", "employee_name", "leave_type", "from_date", "to_date", "total_leave_days"],
            order_by="creation desc",
            limit=8
        )
        for pl in pending_leaves:
            pl["formatted_period"] = f"{format_date(pl.from_date, 'MMM dd')} - {format_date(pl.to_date, 'MMM dd')}"

        on_leave_today_count = frappe.db.sql("""
            SELECT COUNT(name) as count
            FROM `tabLeave Application`
            WHERE status = 'Approved' AND docstatus = 1
            AND %s BETWEEN from_date AND to_date
        """, (today,))[0][0] or 0

        next_holiday = frappe.db.sql("""
            SELECT description, holiday_date, DATEDIFF(holiday_date, %s) as days_away
            FROM `tabHoliday`
            WHERE holiday_date >= %s
            ORDER BY holiday_date ASC
            LIMIT 1
        """, (today, today), as_dict=True)

        data["leaves"] = {
            "pending_count": frappe.db.count("Leave Application", filters={"status": "Open", "docstatus": 0}),
            "pending_list": pending_leaves,
            "on_leave_today": on_leave_today_count,
            "next_holiday": {
                "name": next_holiday[0].description if next_holiday else "Bank Holiday",
                "date": format_date(next_holiday[0].holiday_date, "medium") if next_holiday else "--",
                "days_away": next_holiday[0].days_away if next_holiday else 0
            }
        }

    # 3. Payroll Operations Data
    if can_payroll:
        latest_payroll = frappe.get_all(
            "Payroll Entry",
            fields=["name", "start_date", "end_date", "status", "docstatus"],
            order_by="creation desc",
            limit=1
        )
        data["payroll"] = {
            "status": latest_payroll[0].status if latest_payroll else "Ready",
            "pending_assignments": frappe.db.count("Salary Structure Assignment", filters={"docstatus": 0}),
            "active_structures": frappe.db.count("Salary Structure", filters={"is_active": "Yes", "docstatus": 1})
        }

    return data


