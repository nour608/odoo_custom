# Fraco HR Extension — `hr_fraco`

Odoo 19 custom HR module for Fraco. Built as a learning project covering
models, views, data files, security, wizards, and reports.

---

## Module Structure

```
hr_fraco/
├── __manifest__.py
├── __init__.py
│
├── models/
│   └── hr_employee.py          ← Employee extensions + SQL constraints
│
├── wizard/
│   ├── __init__.py
│   └── hr_schedule_wizard.py   ← Bulk schedule assignment (TransientModel)
│
├── report/
│   ├── __init__.py
│   ├── hr_headcount_report.py      ← AbstractModel: data prep
│   ├── hr_leave_balance_report.py  ← AbstractModel: data prep
│   └── hr_attendance_report.py     ← AbstractModel: data prep
│
├── views/
│   ├── hr_employee_views.xml       ← Form (Fraco Info tab) + List view
│   └── hr_schedule_wizard_views.xml
│
├── report/
│   ├── hr_headcount_report.xml     ← QWeb PDF template + ir.actions.report
│   ├── hr_leave_balance_report.xml
│   └── hr_attendance_report.xml
│
├── security/
│   ├── hr_fraco_groups.xml         ← 3 user groups
│   ├── hr_fraco_rules.xml          ← Record-level rules
│   └── ir.model.access.csv         ← CRUD permissions
│
├── data/
│   ├── hr_department_data.xml
│   ├── hr_job_data.xml
│   ├── hr_work_schedule_data.xml   ← Sun–Thu, Africa/Cairo
│   ├── hr_public_holiday_data.xml  ← Egypt 2025 fixed holidays
│   ├── hr_recruitment_data.xml     ← 7 pipeline stages
│   ├── hr_leave_type_data.xml      ← 4 leave types
│   ├── hr_employee_data.xml        ← 6 seed employees with schedule
│   └── hr_accrual_data.xml         ← Accrual plan + allocations
│
└── demo/
    └── hr_demo_data.xml
```

---

## Feature Status

### 3.1 Employee Management
- ✅ Employee master data + 7 custom fields:
  `national_id`, `hire_source`, `emergency_contact`, `emergency_phone`,
  `years_of_experience`, `employee_code` (auto-generated), `display_info` (computed)
- ✅ Org structure — 5 departments, 6 jobs, reporting hierarchy
- ✅ Auto employee code — sequential `EMP0001`, `EMP0002`, ...
- ✅ National ID validation — 14 digits, numbers only (`@api.constrains`)
- ✅ SQL uniqueness — `UNIQUE(national_id)`, `UNIQUE(employee_code)`
- ✅ Auto-assign manager on department change (`@api.onchange`)

### 3.2 Recruitment
- ✅ Job positions and postings
- ✅ 7-stage applicant pipeline: New → CV Screening → HR Interview →
  Technical Interview → Offer Sent → Hired → Refused
- ✅ Applicant → Employee conversion (built into Odoo)

### 3.3 Leave Management
- ✅ 4 leave types: Annual, Sick, Unpaid, Emergency
- ✅ Approval workflows per type (`leave_validation_type`)
- ✅ Leave accrual plan — 21 days/year (1.75 days/month), with carry-over
- ✅ Allocations seeded for all 6 employees (Annual accrual + Emergency 6-day fixed)
  > ⚠️ Allocations are in **confirm** state after install.
  > Go to **Time Off → Managers → Allocations → select all → Approve**.

### 3.4 Attendance Management
- ✅ Sun–Thu work schedule (9–13, 14–18, Africa/Cairo)
- ✅ Schedule assigned to all 6 employees in data
- ✅ Attendance PDF report (via Print menu on Attendance list)
- ⬜ Automated attendance rules / kiosk integration

### 3.5 Work Schedules & Holidays
- ✅ Sun–Thu 40-hour schedule
- ✅ Egypt 2025 fixed public holidays (8 days via `resource.calendar.leaves`):
  New Year, Coptic Christmas, Jan 25, Sinai Liberation, Labour Day,
  Jun 30, Jul 23, Armed Forces Day
  > ⚠️ Islamic holidays (Eid, Islamic New Year, Prophet's Birthday) must be
  > added manually each year — their dates shift with the lunar calendar.

### 3.6 HR Reporting
- ✅ Headcount report — employees grouped by department (PDF, Print menu)
- ✅ Leave balance report — allocated vs. taken vs. remaining per type (PDF, Print menu)
- ✅ Attendance report — hours worked per employee (PDF, Print menu)

### 3.7 Bulk Operations
- ✅ Bulk work schedule wizard — select employees in list → Action → Assign Work Schedule

### Section 7 — Access Control
- ✅ 3 user groups: HR Admin, HR Manager, HR Employee
- ✅ Record rules: Admin = all, Manager = own department, Employee = self only
- ✅ Field-level security: `national_id` visible to Admin only,
  `hire_source` visible to Admin + Manager

---

## Odoo 16→19 Breaking Changes Encountered

This module was developed targeting Odoo 19. Several field APIs changed from
earlier Odoo versions commonly referenced in tutorials:

| Model | Field | Odoo 16 | Odoo 19 |
|---|---|---|---|
| `hr.leave.type` | `requires_allocation` | `Selection('yes'/'no')` | `Boolean` |
| `hr.leave.type` | `employee_requests` | `Selection('yes')` | `Boolean` |
| `hr.leave.allocation` | `allocation_type` | `'fixed'` | `'regular'` |
| `hr.leave.allocation` | `holiday_type` | `'employee'` | **removed** |
| `hr.leave.allocation` | `state` on create | settable | blocked — only `'confirm'` |
| `hr.leave.accrual.level` | `action_with_unused_accruals` | `'postponed'` | use `can_be_carryover=True` on plan |

**Rule:** Always verify field definitions in the installed Odoo source at
`C:\Program Files\Odoo 19.0.20260309\server\odoo\addons\` before writing data XML.
Never rely on older documentation or tutorials.

---

## Key Concepts (Learning Notes)

### Python model types
| Type | DB table? | Use for |
|---|---|---|
| `models.Model` | Yes, permanent | Everything normal |
| `models.TransientModel` | Yes, temporary (auto-deleted) | Wizards / one-shot dialogs |
| `models.AbstractModel` | No | Pure logic — e.g. report data prep |

### SQL Constraints vs Python Constraints
- `_sql_constraints` → enforced by PostgreSQL; protects even against direct DB writes
- `@api.constrains` → Python only; runs through ORM only

### `eval="True"` vs plain text in XML
- `<field name="active">True</field>` → string `'True'` (truthy but wrong type)
- `<field name="active" eval="True"/>` → Python `True` (correct)
- Use `eval=` for Boolean, Many2many commands (`[(4, ref(...))]`), and Python expressions

### Report naming convention
Report AbstractModel must be named `report.{module}.{template_xml_id}`:
```python
class MyReport(models.AbstractModel):
    _name = 'report.hr_fraco.report_headcount'
```

### Binding actions/reports to list views
```xml
<!-- Appears in Print menu -->
<field name="binding_model_id" ref="hr.model_hr_employee"/>
<field name="binding_type">report</field>

<!-- Appears in Action menu -->
<field name="binding_model_id" ref="hr.model_hr_employee"/>
<field name="binding_type">action</field>
```

### `resource.calendar.leaves` — global time-off
When `resource_id` is not set, a leave applies to **all** employees using that
calendar. This is how public holidays are implemented — no per-employee records needed.
