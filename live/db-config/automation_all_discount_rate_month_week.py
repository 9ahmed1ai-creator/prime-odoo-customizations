# base.automation id 9 on account.move (Prime LIVE), server action 1488 – same code as test rule 10
# Fields: x_all_discount_rate_month (27507), x_all_discount_rate_week (27510)
# All Discount Rate by Month / by Week (company 26, posted, net of credit notes) - for the invoice pivot.
# Each invoice gets its share: s x discounts / net amount before discount of its period x 100
# (s = -1 for credit notes, 0 if not posted). Summed in the pivot by Invoice Date: Month (or Week)
# this gives (period discounts - credit note discounts) / (period sales - credit notes) x 100.
# Weeks start on Sunday, like the pivot for English users (res.lang en_US week_start = 7).
# Recomputes the months / weeks of the saved invoices.
# Run with context {'recompute_all_periods': True} to recompute every month and week.
env.flush_all()
all_periods = bool(env.context.get('recompute_all_periods'))
# Helper columns used by the pivot (module pivot_ratio_measures): every cell of
# "All Discount Rate by Month / Week" = sum(x_net_disc) / sum(x_net_base) x 100.
env.cr.execute("""
    UPDATE account_move
       SET x_net_disc = CASE WHEN state = 'posted'
                THEN (CASE WHEN move_type = 'out_refund' THEN -1 ELSE 1 END)
                     * (COALESCE(customer_value, 0) + COALESCE(value, 0) + COALESCE(bonus_value, 0)
                        + COALESCE(value_slice, 0) + COALESCE(amount_discount_value, 0))
                ELSE 0 END,
           x_net_base = CASE WHEN state = 'posted'
                THEN (CASE WHEN move_type = 'out_refund' THEN -1 ELSE 1 END) * COALESCE(amount_before_discount, 0)
                ELSE 0 END
     WHERE company_id = 26 AND move_type IN ('out_invoice', 'out_refund')
       AND (%s OR id = ANY(%s))
""", (all_periods, records.ids))
env.cr.execute("""
    UPDATE account_move
       SET x_all_discount_rate = CASE WHEN x_net_base <> 0 THEN x_net_disc * 100.0 / x_net_base ELSE 0 END
     WHERE company_id = 26 AND move_type IN ('out_invoice', 'out_refund')
       AND (%s OR id = ANY(%s))
""", (all_periods, records.ids))
env['account.move'].invalidate_model(['x_net_disc', 'x_net_base', 'x_all_discount_rate'])
recs = records.filtered(lambda r: r.company_id.id == 26 and r.invoice_date)
months = list(set([str(r.invoice_date.replace(day=1)) for r in recs]))
weeks = list(set([str(r.invoice_date - datetime.timedelta(days=(r.invoice_date.weekday() + 1) % 7)) for r in recs]))
if all_periods or months:
    env.cr.execute("""
    WITH b AS (
        SELECT id, state, date_trunc('month', invoice_date)::date AS p,
               CASE WHEN move_type = 'out_refund' THEN -1 ELSE 1 END AS s,
               COALESCE(customer_value, 0) + COALESCE(value, 0) + COALESCE(bonus_value, 0)
                 + COALESCE(value_slice, 0) + COALESCE(amount_discount_value, 0) AS d,
               COALESCE(amount_before_discount, 0) AS a
          FROM account_move
         WHERE company_id = 26 AND move_type IN ('out_invoice', 'out_refund') AND invoice_date IS NOT NULL
           AND (%s OR date_trunc('month', invoice_date)::date = ANY(%s::date[]))
    ), t AS (SELECT p, SUM(s * a) AS base FROM b WHERE state = 'posted' GROUP BY p)
    UPDATE account_move m
       SET x_all_discount_rate_month = CASE WHEN b.state = 'posted' AND t.base <> 0 THEN b.s * b.d * 100.0 / t.base ELSE 0 END
      FROM b LEFT JOIN t ON t.p = b.p
     WHERE m.id = b.id
    """, (all_periods, months))
if all_periods or weeks:
    env.cr.execute("""
    WITH b AS (
        SELECT id, state, (invoice_date - EXTRACT(DOW FROM invoice_date)::int) AS p,
               CASE WHEN move_type = 'out_refund' THEN -1 ELSE 1 END AS s,
               COALESCE(customer_value, 0) + COALESCE(value, 0) + COALESCE(bonus_value, 0)
                 + COALESCE(value_slice, 0) + COALESCE(amount_discount_value, 0) AS d,
               COALESCE(amount_before_discount, 0) AS a
          FROM account_move
         WHERE company_id = 26 AND move_type IN ('out_invoice', 'out_refund') AND invoice_date IS NOT NULL
           AND (%s OR (invoice_date - EXTRACT(DOW FROM invoice_date)::int) = ANY(%s::date[]))
    ), t AS (SELECT p, SUM(s * a) AS base FROM b WHERE state = 'posted' GROUP BY p)
    UPDATE account_move m
       SET x_all_discount_rate_week = CASE WHEN b.state = 'posted' AND t.base <> 0 THEN b.s * b.d * 100.0 / t.base ELSE 0 END
      FROM b LEFT JOIN t ON t.p = b.p
     WHERE m.id = b.id
    """, (all_periods, weeks))
env['account.move'].invalidate_model(['x_all_discount_rate_month', 'x_all_discount_rate_week'])
