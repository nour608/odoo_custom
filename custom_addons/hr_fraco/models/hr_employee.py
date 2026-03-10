from odoo import models, fields, api
from odoo.exceptions import ValidationError


class HrEmployeeExtended(models.Model):
    _inherit = 'hr.employee'

    # ===========================
    # SQL Constraints
    # ===========================
    # These are enforced by PostgreSQL directly — faster and safer than Python checks.
    # NOTE: In PostgreSQL, multiple NULL values do NOT violate a UNIQUE constraint,
    # so employees without a national_id won't conflict with each other.
    _sql_constraints = [
        (
            'national_id_unique',
            'UNIQUE(national_id)',
            'This National ID is already registered for another employee.'
        ),
        (
            'employee_code_unique',
            'UNIQUE(employee_code)',
            'Employee Code must be unique.'
        ),
    ]

    # ===========================
    # Custom Fields
    # ===========================
    national_id = fields.Char(
        string='National ID',
        help='14-digit Egyptian National ID'
    )
    hire_source = fields.Selection([
        ('referral', 'Referral'),
        ('website', 'Website'),
        ('agency', 'Agency'),
        ('direct', 'Direct Application'),
    ], string='Hire Source')

    emergency_contact = fields.Char(string='Emergency Contact Name')
    emergency_phone = fields.Char(string='Emergency Contact Phone')

    years_of_experience = fields.Integer(
        string='Years of Experience',
        default=0
    )

    employee_code = fields.Char(
        string='Employee Code',
        readonly=True,
        copy=False
    )

    display_info = fields.Char(
        string='Display Info',
        compute='_compute_display_info'
    )

    # ===========================
    # Computed Methods
    # ===========================
    @api.depends('name', 'department_id', 'job_id')
    def _compute_display_info(self):
        for rec in self:
            parts = [rec.name or '']
            if rec.job_id:
                parts.append(rec.job_id.name)
            if rec.department_id:
                parts.append(rec.department_id.name)
            rec.display_info = ' | '.join(parts)

    # ===========================
    # Validation
    # ===========================
    @api.constrains('national_id')
    def _check_national_id(self):
        for rec in self:
            if rec.national_id:
                if not rec.national_id.isdigit():
                    raise ValidationError(
                        "National ID must contain numbers only!"
                    )
                if len(rec.national_id) != 14:
                    raise ValidationError(
                        f"National ID must be exactly 14 digits. "
                        f"You entered {len(rec.national_id)} digits."
                    )

    # ===========================
    # Onchange
    # ===========================
    @api.onchange('department_id')
    def _onchange_department_id(self):
        """Auto-set manager when department changes"""
        if self.department_id and self.department_id.manager_id:
            self.parent_id = self.department_id.manager_id
        
    # ===========================
    # Override Create
    # ===========================
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('employee_code'):
                # Count existing employees to generate next number
                count = self.search_count([]) + 1
                vals['employee_code'] = f'EMP{count:04d}'
        return super().create(vals_list)