# base.automation id 12 on product.product (server action 1491) and id 14 on product.template (server action 1493), Prime LIVE
# trigger: on_write, trigger_field_ids: [default_code]. Same code on both models.
# Group: res.groups 390 "Edit Product Internal Reference" (xml id product_reference.group_edit_product_reference; there is no
# custom module, the xml id was created by hand). Members on live: see res.groups 390.
# only members of "Edit Product Internal Reference" may change Internal Reference
if not env.user.has_group('product_reference.group_edit_product_reference'):
    raise UserError('You are not allowed to edit the product Internal Reference. Ask an administrator.')
