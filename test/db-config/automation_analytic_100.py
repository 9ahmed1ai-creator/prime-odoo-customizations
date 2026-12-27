# base.automation on account.move.line
# name: التوزيع التحليلي لازم يكون 100% (قيود اليومية)
# trigger: on_create_or_write, trigger_field_ids: [analytic_distribution]
# filter_domain: [('analytic_distribution', '!=', False)]
# action: ir.actions.server, state = code
for line in records:
    dist = line.analytic_distribution or {}
    if not dist:
        continue
    totals = {}
    for key, pct in dist.items():
        acc_ids = [int(x) for x in str(key).split(',') if x]
        for acc in env['account.analytic.account'].browse(acc_ids):
            plan = acc.root_plan_id.name or acc.plan_id.name or '-'
            totals[plan] = totals.get(plan, 0.0) + (pct or 0.0)
    wrong = [(p, t) for p, t in totals.items() if abs(t - 100.0) > 0.001]
    if wrong:
        details = ', '.join(['%s = %.2f%%' % (p, t) for p, t in wrong])
        move_name = (line.move_id.name not in (False, '/') and line.move_id.name) or 'قيد مسودة'
        raise UserError('لا يمكن الحفظ: مجموع نسب التوزيع التحليلي لازم يكون 100%% بالظبط.\nالقيد: %s\nالسطر: %s %s\n%s\nبرجاء تعديل النسب بحيث يكون مجموع كل خطة تحليلية 100%%.' % (move_name, line.account_id.code or '', line.name or '', details))
