# Prime - Odoo 18.0 Enterprise customizations

For the developer: move these changes into the repository connected to the database (Odoo.sh).

- `live/` = running on the live database. `test/` = built on the test database only.
- `modules/` = Odoo modules. `db-config/` = changes made directly in the database; package them as modules.
- Numbers in the files (automation, server action, view, field, plan and company IDs) are database IDs. Use XML IDs or
  settings in the modules instead. The code of the existing custom modules is not included here.

## Which modules to modify and which to add

**Modify (custom modules already installed in the database):**

| Module | Item | Change |
|---|---|---|
| `discount_rate_field` | 3 | `all_discount_rate`: use the net formula (posted, invoices minus credit notes, company 26 only) |
| `discount_types_sales` | 4 | Customer Value editable; value -> %; re-apply the discount when the invoice lines change |
| `shell_purchase_requisition` | 5 | After Exceed activity/email only when the sub-quotas total > parent quota total |

If you prefer not to touch them, put the same logic in a new module that inherits them.

**Add (not in the database repository yet):**

| Module | Item | Status |
|---|---|---|
| `analytic_plan_filter` | 1, 7 | code ready; replaces imported module id 1519 on live |
| `pivot_ratio_measures` | 2, 3 | code ready; replaces imported module id 1520 on live. Add the month/week fields, their automation and the pivot view from `db-config/`, and depend on `discount_types_sales` and `discount_rate_field` |
| `product_reference` | 6 | code ready (`live/modules/product_reference`); replaces group 390, automations 11-14 and views 5502, 5503 |
| `analytic_100` | 8 | to be created from `db-config/` (test only) |
| `pnl_horizontal_groups` | 9 | to be created from `db-config/` (test only) |
| `analytic_pl_drilldown` | 10 | code ready (test only) |
| `pnl_analytic_drilldown` | 11 | code ready, never installed or tested |

## A. Running on live

| # | Change | Source (under `live/`) | Live records | Target module |
|---|---|---|---|---|
| 1 | Analytic filter by plan in financial reports | `modules/analytic_plan_filter` (18.0.1.0.1) | module id 1519 (imported, older technical name) | `analytic_plan_filter` |
| 2 | Pivot ratio measures (All Discount Rate) | `modules/pivot_ratio_measures` (18.0.1.0.3) | module id 1520 (imported, older technical name) | `pivot_ratio_measures` |
| 3 | All Discount Rate: net formula, month/week, invoice pivot | `db-config/automation_all_discount_rate_net.py`, `automation_all_discount_rate_month_week.py`, `pivot_customer_invoices.xml` | automations 8, 9; view 5500; action 261 view_mode; fields `x_all_discount_rate_month`, `x_all_discount_rate_week` (float, stored, readonly, not copied) | formula: `discount_rate_field`; the rest: `pivot_ratio_measures` |
| 4 | Customer discount value <-> % | `db-config/view_customer_value_editable.xml`, `automation_customer_value_to_pct.py`, `automation_lines_reapply_customer_discount.py` | view 5499; automations 6, 7 | `discount_types_sales` |
| 5 | After Exceed email only when sub-quotas total > parent total | `db-config/automation_after_exceed_mail.py` | automation 10 | `shell_purchase_requisition` |
| 6 | Product Internal Reference: unique + restricted to a group | `db-config/automation_product_reference_unique.py`, `automation_product_reference_restrict.py`, `views_product_reference.xml` | group 390; automations 11-14; views 5502, 5503 | `modules/product_reference` |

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

## Replacing what already runs on live

The modules and some technical names were renamed in this repository, so they differ from what is installed on live.
`analytic_plan_filter` (18.0.1.2.0), `pivot_ratio_measures`, `analytic_pl_drilldown` and `product_reference` were installed
and checked under these names on the test database on 2026-12-27, following the steps below. Not done on live yet.
Suggested order:

1. Archive automations 8 and 9 and view 5500 (they use fields owned by module 1520).
2. Uninstall the imported modules 1519 and 1520 (Apps, by ID). If they stay installed, the same field
   (`x_all_discount_rate`) and the same patches are defined twice.
3. Install the new modules. `x_all_discount_rate_month` and `x_all_discount_rate_week` were created by hand on live:
   they stay in place when the old modules are uninstalled. Adopt them through `ir.model.data` if you move them into
   the module.
4. Run the month/week code once with context `{'recompute_all_periods': True}`. All the discount-rate `x_` fields are
   calculated from the invoices, so this fills them again.
5. For items 4, 5 and 6, archive the old automations (6, 7, 10-14) and views (5499, 5502, 5503) when the new code is
   deployed, otherwise the logic runs twice. Move the members of group 390 to the new group.

In step 4, use the code in `db-config/` (it has the new field names); the old code on live uses the previous names.

Renamed fields: the two helper fields on `account.move` are now `x_net_disc` and `x_net_base`; on the test database the
archive flag on analytic plans is now `x_archived` (set the archived plans again).

Deploy to a staging branch built from a recent copy of live and test there before going live.
