# base.automation id 11 on product.product (server action 1490) and id 13 on product.template (server action 1492), Prime LIVE
# trigger: on_create_or_write, trigger_field_ids: [default_code]. Same code on both models.
# product Internal Reference must be unique (product.product / product.template)
for rec in records:
    code = (rec.default_code or '').strip()
    if not code:
        continue
    P = env['product.product'].sudo().with_context(active_test=False)
    if rec._name == 'product.product':
        dom = [('default_code', '=', code), ('id', '!=', rec.id)]
    else:
        dom = [('default_code', '=', code), ('product_tmpl_id', '!=', rec.id)]
    other = P.search(dom, limit=1)
    if other:
        raise UserError('Internal Reference "%s" is already used by product "%s". Internal Reference must be unique.' % (code, other.display_name))
