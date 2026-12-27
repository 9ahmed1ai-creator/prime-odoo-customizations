from odoo import fields, models


class AccountAnalyticAccount(models.Model):
    _inherit = "account.analytic.account"

    x_combo_ids = fields.Many2many(
        "account.analytic.account", "analytic_combine_rel", "combo_id", "account_id",
        string="Drill-down Components", copy=False,
        help="Technical: the accounts this drill-down column combines (P&L analytic columns).",
    )
