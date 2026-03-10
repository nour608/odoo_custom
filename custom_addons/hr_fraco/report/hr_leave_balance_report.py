from odoo import models, api


class ReportHrLeaveBalance(models.AbstractModel):
    _name = 'report.hr_fraco.report_leave_balance'
    _description = 'Leave Balance Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        # Only leave types that track allocations (no point showing Sick Leave
        # balance since it has no allocation limit).
        leave_types = self.env['hr.leave.type'].search(
            [('requires_allocation', '=', 'yes')],
            order='name',
        )
        employees = self.env['hr.employee'].search([], order='name')

        rows = []
        for emp in employees:
            balances = []
            for lt in leave_types:
                # Sum all approved allocations for this employee + leave type.
                # We query hr.leave.allocation directly — it's the clearest approach.
                allocated = sum(
                    alloc.number_of_days
                    for alloc in self.env['hr.leave.allocation'].search([
                        ('employee_id', '=', emp.id),
                        ('holiday_status_id', '=', lt.id),
                        ('state', '=', 'validate'),
                    ])
                )

                # Sum all validated (approved) leave requests taken.
                # hr.leave is the model for leave requests (time-off requests).
                taken = sum(
                    leave.number_of_days
                    for leave in self.env['hr.leave'].search([
                        ('employee_id', '=', emp.id),
                        ('holiday_status_id', '=', lt.id),
                        ('state', '=', 'validate'),
                    ])
                )

                balances.append({
                    'leave_type': lt.name,
                    'allocated': allocated,
                    'taken': taken,
                    'remaining': allocated - taken,
                })

            rows.append({
                'employee': emp,
                'department': emp.department_id.name or '—',
                'balances': balances,
            })

        return {
            'leave_types': leave_types,
            'rows': rows,
        }
