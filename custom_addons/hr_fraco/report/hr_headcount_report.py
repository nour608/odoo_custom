from odoo import models, api


class ReportHrHeadcount(models.AbstractModel):
    """
    AbstractModel = a model with NO database table.
    Odoo uses it purely for logic — no records are saved.

    Report models must follow the naming pattern:
        report.{module_name}.{template_xml_id}

    Odoo finds this class automatically when the report action is triggered,
    calls _get_report_values(), and passes the returned dict to the QWeb template.
    """
    _name = 'report.hr_fraco.report_headcount'
    _description = 'Headcount Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        """
        docids = list of IDs of selected records (we ignore these for a global report).
        data   = optional dict passed from a wizard (unused here).

        Returns a dict — every key becomes a variable accessible in the QWeb template.
        """
        departments = self.env['hr.department'].search([], order='name')

        report_lines = []
        total_employees = 0

        for dept in departments:
            employees = self.env['hr.employee'].search(
                [('department_id', '=', dept.id)],
                order='name',
            )
            if not employees:
                continue
            report_lines.append({
                'dept_name': dept.name,
                'employees': employees,
                'count': len(employees),
            })
            total_employees += len(employees)

        # Employees with no department assigned
        unassigned = self.env['hr.employee'].search(
            [('department_id', '=', False)],
            order='name',
        )
        if unassigned:
            report_lines.append({
                'dept_name': 'No Department',
                'employees': unassigned,
                'count': len(unassigned),
            })
            total_employees += len(unassigned)

        return {
            'report_lines': report_lines,
            'total': total_employees,
        }
