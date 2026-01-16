from odoo import models, fields, api
from datetime import date, timedelta
from odoo.exceptions import UserError, ValidationError

class PayrollJournalLine(models.Model):
    _name = 'hr.payroll.journal.line'
    _description = 'Ligne de journal de paie'

    journal_id = fields.Many2one('hr.payroll.journal', string="Journal", ondelete="cascade")
    employee_id = fields.Many2one('hr.employee', string="Employé" )
    base_salary = fields.Monetary(string="Salaire de base")
    brut_salary = fields.Monetary(string="Salaire brut")
    cnss = fields.Monetary(string="CNSS")
    irpp = fields.Monetary(string="IRPP")
    impos_salary = fields.Monetary(string="Salaire imposable")
    conss = fields.Monetary(string="CONSS")
    net_salary = fields.Monetary(string="Salaire net")

    currency_id = fields.Many2one('res.currency', string="Devise", default=lambda self: self.env.company.currency_id)
