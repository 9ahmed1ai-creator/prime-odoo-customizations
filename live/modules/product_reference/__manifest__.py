{
    "name": "Product Internal Reference: Unique and Restricted",
    "version": "18.0.1.0.0",
    "category": "Inventory/Products",
    "summary": "Internal Reference must be unique; only members of one group can edit it",
    "depends": ["product", "base_automation"],
    "data": [
        "security/groups.xml",
        "data/automations.xml",
        "views/product_views.xml",
    ],
    "installable": True,
    "license": "LGPL-3",
}
