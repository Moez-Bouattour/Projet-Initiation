# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class HrEmployee(models.Model):
    _inherit = "hr.employee"
    _description = "Employee"

    matricule_cnss = fields.Char(
        string="Numéro CNSS", required=False,
    )
    num_chezemployeur = fields.Integer(
        string="Numero chez l\'employeur", required=False,
    )
    slip_ids = fields.One2many(
        "hr.payslip", "employee_id", string="Payslips", readonly=True
    )
    payslip_count = fields.Integer(
        compute="_compute_payslip_count",
        string="Payslip Count",
        groups="l10n_tunisia_payroll.group_payroll_user",
    )

    code = fields.Char(string='Code', required=True)

    departement = fields.Char(string="Nom Département")
    pays = fields.Char(string="Nom du pays")
    enfants = fields.Integer(string="nombre d'enfants")
    nom_adresse = fields.Char(string="Nom Adresse")
    code_postal = fields.Char(string="Code postal")
    num_telephone = fields.Char(string="Numéro de Téléphone")
    email = fields.Char(string="Email")

    banque = fields.Char(string="Nom du banque")
    num_compte_bancaire = fields.Char(string="Numéro du compte bancaire")

    date_naissance = fields.Date(string="Date de naissance")
    lieu_naissance = fields.Char(string="Lieu de naissance")

    champ_etude = fields.Char(string="Champ d'étude")
    num_passeport = fields.Char(string="Numéro de passeport")
    num_permis_travail = fields.Char(string="Numéro de permis de travail")
    date_expiration_permis_travail = fields.Date(string="Date d'expiration de permis de travail")
    num_visa = fields.Char(string="Numéro de visa")
    date_expiration_visa = fields.Date(string="Date d'expiration de visa")

    @api.constrains('code')
    def _check_code_is_integer(self):
        for rec in self:
            if rec.code and not rec.code.isdigit():
                raise ValidationError("Le code doit être un entier.")

    @api.model_create_multi
    def create(self, vals_list):
        new_employees = []
        codes_seen = set()

        for vals in vals_list:
            code = vals.get('code')
            if code:
                if code in codes_seen:
                    raise ValidationError(f"Le code employé '{code}' est dupliqué dans le fichier.")
                codes_seen.add(code)

                existing = self.env['hr.employee'].search([
                    '|',
                    ('code', '=', code),
                    ('name', '=', vals['name'])
                ], limit=1)
                if existing:
                    raise ValidationError(f"Le code employé '{code}' existe déjà pour {existing.name} !")
            vals['barcode'] = code
            dept_name = vals.pop('departement', False)
            if dept_name:
                department = self.env['hr.department'].search([('name', '=', dept_name)], limit=1)
                if not department:
                    department = self.env['hr.department'].create({'name': dept_name})
                vals['department_id'] = department.id

            date_naissance = vals.pop('date_naissance', False)
            if date_naissance:
                vals['birthday'] = date_naissance

            lieu_naissance = vals.pop('lieu_naissance', False)
            if lieu_naissance:
                vals['place_of_birth'] = lieu_naissance

            champ_etude = vals.pop('champ_etude', False)
            if champ_etude:
                vals['study_field'] = champ_etude

            nom_pays = vals.pop('pays', False)
            if nom_pays:
                pays = self.env['res.country'].search([('name', '=', nom_pays)], limit=1)
                if not pays:
                    pays = self.env['res.country'].create({'name': nom_pays})
                vals['country_id'] = pays.id
                vals['country_of_birth'] = pays.id

            nb_enfants = vals.pop('enfants', False)
            if nb_enfants:
                vals['children'] = nb_enfants

            num_tel = vals.pop('num_telephone', False)
            if num_tel:
                vals['mobile_phone'] = num_tel
                vals['work_phone'] = num_tel
                vals['phone'] = num_tel

            email = vals.pop('email', False)
            if email:
                vals['work_email'] = email
                vals['private_email'] = email

            num_passeport = vals.pop('num_passeport', False)
            if num_passeport:
                vals['passport_id'] = num_passeport

            num_permis_travail = vals.pop('num_permis_travail', False)
            if num_permis_travail:
                vals['permit_no'] = num_permis_travail

            date_expiration_permis_travail = vals.pop('date_expiration_permis_travail', False)
            if date_expiration_permis_travail:
                vals['work_permit_expiration_date'] = date_expiration_permis_travail

            num_visa = vals.pop('num_visa', False)
            if num_visa:
                vals['visa_no'] = num_visa

            date_expiration_visa = vals.pop('date_expiration_visa', False)
            if date_expiration_visa:
                vals['visa_expire'] = date_expiration_visa

            address_name = vals.pop('nom_adresse', False)
            if address_name:
                partner = self.env['res.partner'].search([('name', '=', address_name)], limit=1)
                if not partner:
                    code_postal = vals.pop('code_postal', False)
                    pays = self.env['res.country'].search([('name', '=', nom_pays)], limit=1)
                    partner = self.env['res.partner'].create({
                        'name': vals['name'],
                        'street': address_name,
                        'city': lieu_naissance,
                        'country_id': pays.id,
                        'zip': code_postal,
                        'mobile': num_tel,
                        'email': email
                    })

                bank_name = vals.pop('banque', False)
                account_number = vals.pop('num_compte_bancaire', False)
                if bank_name and account_number:
                    bank = self.env['res.bank'].search([('name', '=', bank_name)], limit=1)
                    if not bank:
                        bank = self.env['res.bank'].create({'name': bank_name})

                    bank_account = self.env['res.partner.bank'].search([('acc_number', '=', account_number)], limit=1)
                    if bank_account and bank_account.partner_id.id != partner.id:
                        raise ValidationError(f"Le numéro du banque '{account_number}' existe déjà pour l'emloyé ayant le code {code} !")

                    if not bank_account:
                        bank_account = self.env['res.partner.bank'].create({
                            'acc_number': account_number,
                            'partner_id': partner.id,
                            'bank_id': bank.id,
                        })

                    vals['bank_account_id'] = bank_account.id

                vals['address_home_id'] = partner.id

            employee = super(HrEmployee, self).create(vals)
            new_employees.append(employee.id)

        return self.browse(new_employees)

    @api.model
    def get_import_templates(self):
        return [{
            'label': _("Modèle d'importation pour employés"),
            'template': '/l10n_tunisia_payroll/static/xls/employes.xlsx'
        }]

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        res['code'] = False
        return res

    def _compute_payslip_count(self):
        for employee in self:
            employee.payslip_count = len(employee.slip_ids)

    def action_save(self):
        return True


