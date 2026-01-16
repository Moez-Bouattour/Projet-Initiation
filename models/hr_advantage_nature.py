from odoo import models, fields

class AdvantageNature(models.Model):
    _name = 'hr.advantage.nature'
    _description = 'Avantage en Nature'

    name = fields.Char(string="Nom")
    amount = fields.Float(string="Montant")
    payslip_id = fields.Many2one('hr.payslip', string="Payslip", required=True, ondelete='cascade')
