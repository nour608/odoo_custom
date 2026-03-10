from odoo import models, fields, api
from odoo.exceptions import UserError


class HrScheduleWizard(models.TransientModel):
    """
    TransientModel = a wizard. Records are stored temporarily in the database
    and auto-deleted after a few hours. Perfect for "one-shot" operations.

    This wizard lets HR assign a work schedule to many employees at once
    instead of opening each employee record individually.
    """
    _name = 'hr.schedule.wizard'
    _description = 'Bulk Work Schedule Assignment'

    employee_ids = fields.Many2many(
        comodel_name='hr.employee',
        string='Employees',
        required=True,
    )

    resource_calendar_id = fields.Many2one(
        comodel_name='resource.calendar',
        string='Work Schedule',
        required=True,
    )

    @api.model
    def default_get(self, fields_list):
        """
        default_get runs before the wizard form opens.
        We use it to pre-fill the employee list from whatever records
        the user had selected in the employee list view.

        self.env.context is a dict that Odoo populates with 'active_ids'
        when an action is triggered from a list view selection.
        """
        res = super().default_get(fields_list)
        active_ids = self.env.context.get('active_ids', [])
        if active_ids and 'employee_ids' in fields_list:
            res['employee_ids'] = [fields.Command.set(active_ids)]
        return res

    def action_assign_schedule(self):
        """
        Called when the user clicks "Assign Schedule" in the wizard.

        self.employee_ids is a recordset — Odoo's version of a list of records.
        .write() on a recordset updates ALL records in one SQL UPDATE statement.
        """
        if not self.employee_ids:
            raise UserError('Please select at least one employee.')

        self.employee_ids.write({
            'resource_calendar_id': self.resource_calendar_id.id,
        })

        # Return a notification instead of silently closing the wizard.
        # 'ir.actions.act_window_close' tells Odoo to close the dialog.
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Schedule Assigned',
                'message': (
                    f'Work schedule "{self.resource_calendar_id.name}" '
                    f'assigned to {len(self.employee_ids)} employee(s).'
                ),
                'type': 'success',
                'next': {'type': 'ir.actions.act_window_close'},
            },
        }
