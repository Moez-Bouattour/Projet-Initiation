from odoo import fields, models, api
from odoo.exceptions import ValidationError


class PayslipMajoration(models.Model):
    _name = "hr.maj.payslip"
    _description = "Paramétrage des majorations du bulletin"

    amount_percentage_hours_night = fields.Float(string="Majoration heures de nuit", default=0.0)
    amount_percentage_hours_overtime = fields.Float(string="Majoration heures supplémentaires", default=0.0)

    @api.model
    def create(self, vals):
        res = super().create(vals)
        res._apply_to_hourly_contracts()
        return res

    def write(self, vals):
        res = super().write(vals)
        self._apply_to_hourly_contracts()
        return res

    def _apply_to_hourly_contracts(self):
        contracts = self.env['hr.contract'].search([('salary_type', '=', 'hourly')])
        for contract in contracts:
            contract.amount_percentage_hours_night = self.amount_percentage_hours_night
            contract.amount_percentage_hours_overtime = self.amount_percentage_hours_overtime

    def name_get(self):
        return [(rec.id, "Paramétrage du taux de majoration") for rec in self]

    @api.constrains('amount_percentage_hours_night', 'amount_percentage_hours_overtime')
    def _check_positive_percentages(self):
        for record in self:
            if record.amount_percentage_hours_night < 0 or record.amount_percentage_hours_night > 100:
                raise ValidationError("La majoration des heures de nuit doit être entre 0 % et 100 % .")
            if record.amount_percentage_hours_overtime < 0 or record.amount_percentage_hours_overtime > 100:
                raise ValidationError("La majoration des heures supplémentaires doit être entre 0 % et 100 % .")
