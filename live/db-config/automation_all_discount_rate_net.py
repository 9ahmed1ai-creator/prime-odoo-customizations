# base.automation id 8 on account.move (Prime LIVE), server action 1487
# name: All Discount Rate: صافي الفواتير − المرتجعات (company 26, posted)
# trigger: on_create_or_write, filter: move_type in (out_invoice, out_refund) and company_id = 26
# trigger fields: amount_before_discount, customer_value, value, bonus_value, value_slice, amount_discount_value,
#                 total_discount_amount, rate, state, invoice_line_ids, move_type, invoice_date
#
# All Discount Rate (company 26, posted, net of credit notes)
#   = (discounts on posted invoices - discounts on posted credit notes)
#     / (amount before discount of posted invoices - of posted credit notes) x 100, 2 decimals
# discounts = customer_value + value (exception) + bonus_value + value_slice + amount_discount_value
# The same company-wide figure is written on every invoice of company 26 / credit note.
# Replaces the module's own figure (all companies, all states, credit notes added instead of subtracted).
env.flush_all()
env.cr.execute("""
    SELECT COALESCE(SUM(CASE WHEN move_type = 'out_refund' THEN -1 ELSE 1 END
               * (COALESCE(customer_value, 0) + COALESCE(value, 0) + COALESCE(bonus_value, 0)
                  + COALESCE(value_slice, 0) + COALESCE(amount_discount_value, 0))), 0),
           COALESCE(SUM(CASE WHEN move_type = 'out_refund' THEN -1 ELSE 1 END
               * COALESCE(amount_before_discount, 0)), 0)
      FROM account_move
     WHERE company_id = 26 AND state = 'posted' AND move_type IN ('out_invoice', 'out_refund')
""")
disc, base = env.cr.fetchone()
rate = round(disc * 100.0 / base, 2) if base else 0.0
env.cr.execute("""
    UPDATE account_move SET all_discount_rate = %s
     WHERE company_id = 26 AND move_type IN ('out_invoice', 'out_refund')
       AND (all_discount_rate IS NULL OR all_discount_rate <> %s)
""", (rate, rate))
env['account.move'].invalidate_model(['all_discount_rate'])
