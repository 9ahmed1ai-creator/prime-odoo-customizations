# Prime - Odoo 18.0 Enterprise customizations

For the developer: move these changes into the repository connected to the database (Odoo.sh).

- `live/` = running on the live database. `test/` = built on the test database only.
- `modules/` = Odoo modules. `db-config/` = changes made directly in the database; package them as modules.
- Numbers in the files (automation, server action, view, field, plan and company IDs) are database IDs. Use XML IDs or
  settings in the modules instead. Custom modules `discount_types_sales` and `shell_purchase_requisition` are already
  in the database and are not included here.

## A. Running on live

| # | Change | Source (under `live/`) | Live records | Target module |
|---|---|---|---|---|
| 1 | Analytic filter by plan in financial reports | `modules/analytic_plan_filter` (18.0.1.0.1) | module installed | same |
| 2 | Pivot ratio measures (All Discount Rate) | `modules/pivot_ratio_measures` (18.0.1.0.3) | module installed | same |
| 3 | All Discount Rate: net formula, month/week, invoice pivot | `db-config/automation_all_discount_rate_net.py`, `automation_all_discount_rate_month_week.py`, `pivot_customer_invoices.xml` | automations 8, 9; view 5500; action 261 view_mode; fields `x_all_discount_rate_month`, `x_all_discount_rate_week` (float, stored, readonly, not copied) | add to `pivot_ratio_measures` |
| 4 | Customer discount value <-> % | `db-config/view_customer_value_editable.xml`, `automation_customer_value_to_pct.py`, `automation_lines_reapply_customer_discount.py` | view 5499; automations 6, 7 | new `customer_discount` (depends `discount_types_sales`) |
| 5 | After Exceed email only when sub-quotas total > parent total | `db-config/automation_after_exceed_mail.py` | automation 10 | new `quota_after_exceed` (depends `shell_purchase_requisition`), or change the condition in that module |
| 6 | Product Internal Reference: unique + restricted to a group | `db-config/automation_product_reference_unique.py`, `automation_product_reference_restrict.py`, `views_product_reference.xml` | group 390; automations 11-14; views 5502, 5503 | new `product_reference` |

Trigger fields: automations 8 and 9 = `amount_before_discount, amount_discount_value, bonus_value, customer_value,
invoice_date, invoice_line_ids, move_type, rate, state, total_discount_amount, value, value_slice`; 11-14 = `default_code`.

## B. On test only (go live only after approval)

| # | Change | Source (under `test/`) | Note |
|---|---|---|---|
| 7 | Analytic plans: archive + choose plan first in the distribution popup | `modules/analytic_plan_filter` (18.0.1.2.0) | newer version of item 1; same module name, so only one version per branch |
| 8 | Analytic distribution must total 100% per plan | `db-config/automation_analytic_100.py` | package as `analytic_100` |
| 9 | P&L horizontal groups: Branch, Customer Channel, Management, Car | `db-config/pnl_horizontal_groups.json` | check the plan IDs on the target database |
| 10 | P&L by Analytic (Drill-down) menu | `modules/analytic_pl_drilldown` (18.0.1.0.0) | uses `x_plan125_id` to `x_plan128_id`: check the plan IDs |
| 11 | P&L "Combine" column | `modules/pnl_analytic_drilldown` (18.0.1.1.0) | Python; never installed or tested; depends on item 7 |

The other files in `test/` are the test copies of items 2, 3 and 4. For live, use the `live/` files.

## Important

- The items in section A already run in the live database. When a module that replaces them is installed, archive the
  matching old records in the same deployment, otherwise the logic runs twice.
- Do not delete the existing `x_` fields on invoices: they hold data. Adopt them through `ir.model.data`.
- Deploy to a staging branch built from a recent copy of live and test there before going live.
