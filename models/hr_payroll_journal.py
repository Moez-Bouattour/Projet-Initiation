from babel.dates import get_month_names

from odoo import models, fields, api
from datetime import date, timedelta
from odoo.exceptions import UserError, ValidationError


class PayrollJournal(models.Model):
    _name = 'hr.payroll.journal'
    _description = 'Journal de paie'

    month = fields.Selection(
        selection=[(str(i), date(2000, i, 1).strftime('%B')) for i in range(1, 13)],
        string='Mois',
        required=True,
        default=lambda self: str(date.today().month)
    )
    year = fields.Selection(
        selection=[(str(y), str(y)) for y in range(2000, date.today().year + 6)],
        string='Année',
        required=True,
        default=lambda self: str(date.today().year)
    )

    salary_type = fields.Selection([
        ('monthly', 'Salaire mensuel'),
        ('hourly', 'Salaire horaire'),
        ('all', 'Tous les types')
    ], string="Type de salaire", default='monthly')

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        readonly=True,
        copy=False,
        default=lambda self: self.env.company,
        states={"draft": [("readonly", False)]},
    )
    line_ids = fields.One2many('hr.payroll.journal.line', 'journal_id', string="Lignes de journal")
    total_base = fields.Float(string="Total Salaire Base", compute="_compute_totals")
    total_brut = fields.Float(string="Total Salaire Brut", compute="_compute_totals")
    total_cnss = fields.Float(string="Total CNSS", compute="_compute_totals")
    total_irpp = fields.Float(string="Total IRPP", compute="_compute_totals")
    total_impos = fields.Float(string="Total Salaire imposable", compute="_compute_totals")
    total_conss = fields.Float(string="Total CONSS", compute="_compute_totals")
    total_net = fields.Float(string="Total Salaire Net", compute="_compute_totals")

    month_name = fields.Char(string="Nom du mois", compute="_compute_month_name", store=True)

    number = fields.Char(
        string="Référence",
        readonly=True,
        copy=False,
        states={"draft": [("readonly", False)]},
    )

    state = fields.Selection(
        [
            ("draft", "Brouillon"),
            ("done", "Fait"),
        ],
        string="Statut",
        index=True,
        readonly=True,
        copy=False,
        default="draft")

    @api.depends('month')
    def _compute_month_name(self):
        for rec in self:
            if rec.month:
                rec.month_name = get_month_names('wide', locale='fr_FR').get(int(rec.month))
            else:
                rec.month_name = ''
    @api.depends('line_ids')
    def _compute_totals(self):
        for record in self:
            record.total_base = sum(line.base_salary for line in record.line_ids)
            record.total_brut = sum(line.brut_salary for line in record.line_ids)
            record.total_cnss = sum(line.cnss for line in record.line_ids)
            record.total_irpp = sum(line.irpp for line in record.line_ids)
            record.total_impos = sum(line.impos_salary for line in record.line_ids)
            record.total_conss = sum(line.conss for line in record.line_ids)
            record.total_net = sum(line.net_salary for line in record.line_ids)


    @api.model
    def _get_payslips(self, month, year, salary_type):
        Payslip = self.env['hr.payslip']
        month = int(month)
        year = int(year)
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            end_date = date(year, month + 1, 1) - timedelta(days=1)

        if salary_type == 'all':
            return Payslip.search([
                ('date_from', '>=', start_date),
                ('date_to', '<=', end_date),
                ('state', '=', 'done'),
            ])
        else:
            return Payslip.search([
                ('date_from', '>=', start_date),
                ('date_to', '<=', end_date),
                ('state', '=', 'done'),
                ('salary_type', '=', salary_type)
            ])

    def action_generate_lines(self):
        self.ensure_one()
        if not self.month or not self.year:
            raise UserError("Veuillez spécifier le mois et l'année.")

        else:
            payslips = self._get_payslips(self.month, self.year, self.salary_type)

            if not payslips:
                raise UserError("Aucune fiche de paie trouvée pour cette période.")

            self.line_ids.unlink()
            for payslip in self:
                number = payslip.number or self.env["ir.sequence"].next_by_code(
                    "slip.journal"
                )

                lines = []
                for slip in payslips:
                    base = slip.line_ids.filtered(lambda l: l.code == 'BASIC').total
                    brut = slip.line_ids.filtered(lambda l: l.code == 'BRUT').total
                    cnss = slip.line_ids.filtered(lambda l: l.code == 'CNSS').total
                    irpp = slip.line_ids.filtered(lambda l: l.code == 'IRPP').total
                    impos = slip.line_ids.filtered(lambda l: l.code == 'C_IMP').total
                    conss = slip.line_ids.filtered(lambda l: l.code == 'CONSS').total
                    net = slip.line_ids.filtered(lambda l: l.code == 'NET').total
                    lines.append((0, 0, {
                        'employee_id': slip.employee_id.id,
                        'base_salary': base,
                        'brut_salary': brut,
                        'cnss': cnss,
                        'irpp': irpp,
                        'impos_salary': impos,
                        'conss': conss,
                        'net_salary': net,
                    }))
                self.write({'line_ids': lines,'number':number})

    @api.onchange('month','year','salary_type')
    def _onchange_line_ids(self):
        self.line_ids = [(5, 0, 0)]


    def action_print_report(self):
        self.ensure_one()

        if not self.month or not self.year:
            raise UserError("Veuillez spécifier le mois et l'année.")

        if not self.line_ids:
            raise UserError("Veuillez générer les lignes du journal avant d'imprimer.")

        payslips = self. _get_payslips(self.month,self.year,self.salary_type)
        if not payslips:
            raise UserError("Aucune fiche de paie trouvée pour cette période.")

        return self.env.ref('l10n_tunisia_payroll.payroll_journal_report_pdf').report_action(self)

    def name_get(self):
        return [(rec.id, rec.number) for rec in self]

    def action_set_to_done(self):
        self.state = 'done'



