# base.automation id 7 on account.move (Prime LIVE), server action 1486
# name: خصم العميل: تحديث القيمة وسطر الخصم مع تغيير السطور
# trigger: on_change, on_change_field_ids: [invoice_line_ids]
# Invoice lines changed -> re-apply the Customer Discount %.
# The discount module (discount_types_sales) only rebuilds Customer Value and the Cust_Disc_Type line
# when the % itself changes (_onchange_total_discount_amount); this runs that same onchange when
# the lines change, so the % set from the customer type (e.g. 3.5 % Wholesale) gives a value and a
# line right away, and the value follows the lines.
rec = env.context.get('onchange_self')
if rec is not None and rec.total_discount_amount and rec.amount_before_discount:
    target = rec.amount_before_discount * rec.total_discount_amount / 100.0
    if abs((rec.customer_value or 0.0) - target) > 0.001:
        rec._onchange_total_discount_amount()
