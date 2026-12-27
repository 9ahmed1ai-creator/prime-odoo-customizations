{
    "name": "Analytic Filter by Plan",
    "version": "18.0.1.0.1",
    "summary": "Financial reports: Plan field above Accounts field; accounts list limited to the chosen plan(s)",
    "category": "Accounting/Accounting",
    "depends": ["account_reports"],
    "assets": {
        "web.assets_backend": [
            "analytic_plan_filter/static/src/analytic_plan_filter.js",
            "analytic_plan_filter/static/src/analytic_plan_filter.xml",
        ],
    },
    "license": "LGPL-3",
    "installable": True,
}
