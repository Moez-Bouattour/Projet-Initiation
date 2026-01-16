# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models,api,_
from odoo.exceptions import ValidationError


class HrContract(models.Model):
    """
    Employee contract based on the visa, work permits
    allows to configure different Salary structure
    """

    _inherit = "hr.contract"
    _description = "Employee Contract"

    struct_id = fields.Many2one(
        "hr.payroll.structure",
        string="Salary Structure",

    )
    schedule_pay = fields.Selection(
        [
            ("monthly", "Monthly"),
            ("quarterly", "Quarterly"),
            ("semi-annually", "Semi-annually"),
            ("annually", "Annually"),
            ("weekly", "Weekly"),
            ("bi-weekly", "Bi-weekly"),
            ("bi-monthly", "Bi-monthly"),
        ],
        string="Scheduled Pay",
        index=True,
        default="monthly",
        help="Defines the frequency of the wage payment.",
    )
    resource_calendar_id = fields.Many2one(
        required=True, help="Employee's working schedule."
    )
    mois = fields.Integer(
        string='Nombre mois',
        required=True,
        default=12
    )

    code_emp = fields.Integer(string='Code', store=False)

    view_advantages_nature = fields.Boolean(string="Afficher les avantages en nature", default=False)

    salary_type = fields.Selection([
        ('monthly', 'Salaire mensuel'),
        ('hourly', 'Salaire horaire'),
    ], string="Type de salaire", default='monthly')

    night_hours = fields.Float(string="Heures de nuit", default=0.0)
    overtime_hours = fields.Float(string="Heures supplémentaires", default=0.0)
    amount_percentage_hours_night = fields.Float(string="Majoration heures de nuit", default=0)
    amount_percentage_hours_overtime = fields.Float(string="Majoration heures supplémentaires", default=0)

    date_debut = fields.Date(string="Date de début de contrat")
    date_fin = fields.Date(string="Date de fin de contrat")
    type_salaire = fields.Selection([
        ('Mensuel', 'Mensuel'),
        ('Horaire', 'Horaire'),
    ], string="Type de salaire")

    nom_contrat = fields.Char(string="Référence du contrat")

    @api.model
    def create(self, vals):
        code = vals.get('code_emp')
        if code and not vals.get('employee_id'):
            employee = self.env['hr.employee'].search([('code', '=', code)], limit=1)

            if not employee:
                raise ValidationError(f"Aucun employé trouvé avec le code '{code}'.")

            vals['employee_id'] = employee.id

            if employee.department_id:
                vals['department_id'] = employee.department_id.id

            if employee.job_id:
                vals['job_id'] = employee.job_id.id

        nom_contrat = vals.pop('nom_contrat', False)
        if nom_contrat:
            vals['name'] = nom_contrat

        maj = self.env['hr.maj.payslip'].search([], limit=1)
        if maj:
            vals['amount_percentage_hours_night'] = maj.amount_percentage_hours_night
            vals['amount_percentage_hours_overtime'] = maj.amount_percentage_hours_overtime

        structure = self.env['hr.payroll.structure'].search([('name', '=', 'Paie Tunisie')], limit=1)
        if structure:
            vals['struct_id'] = structure.id

        date_debut = vals.pop('date_debut', False)
        if date_debut:
            vals['date_start'] = date_debut

        date_fin = vals.pop('date_fin', False)
        if date_fin:
            vals['date_end'] = date_fin

        type_salaire = vals.pop('type_salaire', False)
        if type_salaire:
            if type_salaire.strip().lower() == 'mensuel':
                vals['salary_type'] = 'monthly'
            elif type_salaire.strip().lower() == 'horaire':
                vals['salary_type'] = 'hourly'

        contract = super(HrContract, self).create(vals)

        if contract.employee_id:
            contract.employee_id.contract_id = contract

        return contract

    @api.model
    def get_import_templates(self):
        return [{
            'label': _("Modèle d'importation pour contrats"),
            'template': '/l10n_tunisia_payroll/static/xls/contrats.xlsx'
        }]

    @api.onchange('salary_type')
    def _onchange_salary_type(self):

        if self.salary_type == 'hourly':
            self.wage = 2.780
            config = self.env['hr.maj.payslip'].search([], limit=1)
            self.amount_percentage_hours_night = config.amount_percentage_hours_night
            print(config.amount_percentage_hours_night)
            self.amount_percentage_hours_overtime = config.amount_percentage_hours_overtime
            self.contract_type_id = self.env['hr.contract.type'].search([('name', '=', 'Temporaire')])

        elif self.salary_type == 'monthly':
            self.contract_type_id = self.env['hr.contract.type'].search([('name', '=', 'Permanent')])

    def get_all_structures(self):
        """
        @return: the structures linked to the given contracts, ordered by
                 hierachy (parent=False first, then first level children and
                 so on) and without duplicata
        """
        structures = self.mapped("struct_id")
        if not structures:
            return []
        # YTI TODO return browse records
        return list(set(structures._get_parent_structure().ids))

    def get_attribute(self, code, attribute):
        return self.env["hr.contract.advantage.template"].search(
            [("code", "=", code)], limit=1
        )[attribute]

    def set_attribute_value(self, code, active):
        for contract in self:
            if active:
                value = (
                    self.env["hr.contract.advantage.template"]
                    .search([("code", "=", code)], limit=1)
                    .default_value
                )
                contract[code] = value
            else:
                contract[code] = 0.0


    def action_save(self):
        return True