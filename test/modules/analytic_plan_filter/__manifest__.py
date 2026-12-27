{
    "name": "Analytic Plans: Filter by Plan & Archive",
    "version": "18.0.1.2.0",
    "summary": "Analytic distribution popup: choose the plan first, then an account of that plan. P&L analytic filter: Plans above Accounts, accounts limited to the chosen plan; "
               "Archive / Unarchive for analytic plans (archived plans hidden from the P&L filter)",
    "category": "Accounting/Accounting",
    "depends": ["analytic", "account_reports"],
    "data": [
        "data/plan_archive.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "analytic_plan_filter/static/src/analytic_plan_filter.js",
            "analytic_plan_filter/static/src/analytic_plan_filter.xml",
            "analytic_plan_filter/static/src/distribution_plan_first.js",
            "analytic_plan_filter/static/src/distribution_plan_first.xml",
        ],
    },
    "license": "LGPL-3",
    "installable": True,
}
