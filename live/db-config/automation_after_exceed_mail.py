# base.automation id 10 on mail.activity (Prime LIVE), server action 1489
# name: After Exceed mail only if sub-quotas total > parent total
# trigger: on_create
# filter_domain: [('res_model','=','purchase.requisition'),('summary','=like','Sub Quota After Exceed Approval Required%')]
# Works around module shell_purchase_requisition, which creates the activity in Python.
#
# send the "After Exceed Approval Required" activity/email ONLY when the sum of the
# sub-quotas' Total Amount is greater than the parent (main) quota's Total Amount.
for act in records:
    if act.res_model != 'purchase.requisition' or not act.res_id:
        continue
    if not (act.summary or '').startswith('Sub Quota After Exceed Approval Required'):
        continue
    quota = env['purchase.requisition'].sudo().browse(act.res_id).exists()
    if not quota or not quota.parent_quota_id:
        continue
    parent = quota.parent_quota_id
    subs = parent.sub_quota_ids.filtered(lambda s: s.state not in ('rejected', 'cancel', 'reject'))
    subs_total = sum(subs.mapped('total_amount'))
    if subs_total > parent.total_amount:
        continue  # exceeded -> keep the activity and the email
    msgs = env['mail.message'].sudo().search([
        ('model', '=', 'purchase.requisition'),
        ('res_id', '=', quota.id),
        ('message_type', '=', 'user_notification'),
        ('subject', 'ilike', 'After Exceed Approval Required'),
        ('create_date', '>=', act.create_date),
    ])
    msgs.unlink()
    log('after-exceed mail skipped for %s: sub-quotas total %s <= parent total %s' % (quota.name, subs_total, parent.total_amount))
    act.sudo().unlink()
