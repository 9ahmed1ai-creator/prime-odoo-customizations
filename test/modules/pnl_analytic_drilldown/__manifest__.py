{
    "name": "P&L Analytic 'Combine' Column",
    "version": "18.0.1.1.0",
    "category": "Accounting/Reporting",
    "summary": "P&L Analytic filter: third field 'Combine' -> one column for the intersection of the chosen accounts",
    "description": """
Adds a third field "Combine" under Plans and Accounts in the financial reports' Analytic filter.
The accounts chosen there (e.g. Branch A + IT, or Branch A + HR + Car 246) are shown in ONE extra column
"Branch A › IT": only the amounts whose analytic distribution line carries all of them, prorated by the
distribution %. Plans and Accounts keep working as before.
Technical: the combination is a technical analytic account in the plan "Combine (technical)";
its rows are added to the report's analytic temp table (one row per distribution key, balance x %).
""",
    "depends": ["account_reports", "analytic", "analytic_plan_filter"],
    "data": ["data/plan.xml"],
    "assets": {
        "web.assets_backend": [
            "pnl_analytic_drilldown/static/src/combine_filter.js",
            "pnl_analytic_drilldown/static/src/combine_filter.xml",
        ],
    },
    "installable": True,
    "license": "LGPL-3",
}
