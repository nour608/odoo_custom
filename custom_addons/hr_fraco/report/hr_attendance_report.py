from odoo import models, api


class ReportHrAttendance(models.AbstractModel):
    _name = 'report.hr_fraco.report_attendance'
    _description = 'Attendance Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        employees = self.env['hr.employee'].search([], order='name')

        rows = []
        for emp in employees:
            # hr.attendance stores individual check-in / check-out pairs.
            # worked_hours is a stored computed field: (check_out - check_in) in hours.
            records = self.env['hr.attendance'].search(
                [('employee_id', '=', emp.id)],
                order='check_in desc',
            )
            if not records:
                continue

            rows.append({
                'employee': emp,
                'department': emp.department_id.name or '—',
                'records': records,
                'total_hours': round(sum(r.worked_hours for r in records), 2),
            })

        return {'rows': rows}
