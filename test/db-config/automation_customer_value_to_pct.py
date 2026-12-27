# base.automation id 7 on account.move (Prime TEST)
# name: خصم العميل: القيمة ← النسبة (Customer Value → Customer Discount %)
# trigger: on_change, on_change_field_ids: [customer_value] (field id 19399, module discount_types_sales)
# action: ir.actions.server id 1488, state = code
# Reverse of the module's onchange (Customer Discount % -> Customer Value -> Cust_Disc_Type line):
# typing the value sets the % = value / amount_before_discount * 100, and the module's own
# onchange on the % then rebuilds the Cust_Disc_Type line with that value.
# On-change automations must return action = {'value': {...}}; assigning on `record` is discarded.
base = record.amount_before_discount
if base:
    pct = (record.customer_value or 0.0) * 100.0 / base
    if abs(pct - (record.total_discount_amount or 0.0)) > 0.0000001:
        action = {'value': {'total_discount_amount': pct}}
