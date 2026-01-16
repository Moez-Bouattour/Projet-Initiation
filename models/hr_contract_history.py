from odoo import fields, models,api


class HrContractHistory(models.Model):
    _inherit = "hr.contract.history"
    _description = "Employee Contract History"

    salary_type = fields.Selection(string="Type de salaire", related="contract_id.salary_type", store=False)

