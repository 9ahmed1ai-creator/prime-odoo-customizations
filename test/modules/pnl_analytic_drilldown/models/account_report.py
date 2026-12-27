from odoo import api, models

COMBO_SEP = " › "
OPTION = "combine_accounts"


class AccountReport(models.Model):
    _inherit = "account.report"

    @api.model
    def _combine_tech_plan(self):
        return self.env.ref("pnl_analytic_drilldown.plan_combine_technical", raise_if_not_found=False)

    @api.model
    def _combine_account(self, accounts, plan):
        """Technical account standing for the intersection of `accounts` (created if needed)."""
        Account = self.env["account.analytic.account"].sudo().with_context(active_test=False)
        accounts = accounts.sorted(lambda a: (a.root_plan_id.sequence, a.root_plan_id.id, a.id))
        name = COMBO_SEP.join(accounts.mapped("name"))
        wanted = sorted(accounts.ids)
        for combo in Account.search([("plan_id", "=", plan.id), ("name", "=", name)]):
            if sorted(combo.x_combo_ids.ids) == wanted:
                return combo
        return Account.create({
            "name": name,
            "plan_id": plan.id,
            "company_id": False,
            "x_combo_ids": [(6, 0, wanted)],
        })

    def get_options(self, previous_options):
        plan = self._combine_tech_plan()
        previous_options = dict(previous_options or {})
        combine = previous_options.get(OPTION) or []
        if not plan or not self.filter_analytic_groupby:
            return super().get_options(previous_options)
        Account = self.env["account.analytic.account"].sudo().with_context(active_test=False)
        tech_ids = set(Account.search([("plan_id", "=", plan.id)]).ids)
        selected = [i for i in (previous_options.get("analytic_accounts_groupby") or []) if i not in tech_ids]
        combine = Account.browse([i for i in combine if i not in tech_ids]).exists()
        previous_options["analytic_accounts_groupby"] = list(selected)
        if len(combine) >= 2:
            previous_options["analytic_accounts_groupby"].append(self._combine_account(combine, plan).id)
        elif len(combine) == 1 and combine.id not in selected:
            previous_options["analytic_accounts_groupby"].append(combine.id)
        options = super().get_options(previous_options)
        options["analytic_accounts_groupby"] = selected   # what the Accounts field shows
        options[OPTION] = combine.ids                     # what the Combine field shows
        return options

    def _prepare_lines_for_analytic_groupby(self):
        res = super()._prepare_lines_for_analytic_groupby()
        plan = self._combine_tech_plan()
        if not plan:
            return res
        combos = self.env["account.analytic.account"].sudo().with_context(active_test=False).search(
            [("plan_id", "=", plan.id), ("x_combo_ids", "!=", False)])
        if not combos:
            return res
        cr = self.env.cr
        table = "analytic_temp_account_move_line"
        cr.execute(
            f"SELECT 1 FROM {table} WHERE analytic_distribution::text = ANY(%s) LIMIT 1",
            [[str(i) for i in combos.ids]],
        )
        if cr.fetchone():  # already added in this transaction
            return res
        cr.execute(
            "SELECT column_name FROM information_schema.columns WHERE table_name = %s ORDER BY ordinal_position",
            [table],
        )
        columns = [row[0] for row in cr.fetchall()]
        if "analytic_distribution" not in columns or "balance" not in columns:
            return res
        scaled = {"balance", "debit", "credit"}
        select = []
        for col in columns:
            if col == "analytic_distribution":
                select.append("to_jsonb(%(combo)s::int)")
            elif col in scaled:
                select.append(f'aml."{col}" * k.pct::numeric / 100')
            else:
                select.append(f't."{col}"')
        query = f"""
            INSERT INTO {table} ({", ".join('"%s"' % c for c in columns)})
            SELECT {", ".join(select)}
              FROM account_move_line aml
              JOIN LATERAL jsonb_each_text(aml.analytic_distribution) AS k(key, pct) ON TRUE
              JOIN LATERAL (SELECT * FROM {table} tt WHERE tt.id = aml.id LIMIT 1) t ON TRUE
             WHERE aml.analytic_distribution IS NOT NULL
               AND string_to_array(k.key, ',')::int[] @> %(parts)s::int[]
        """
        for combo in combos:
            cr.execute(query, {"combo": combo.id, "parts": combo.x_combo_ids.ids})
        return res
