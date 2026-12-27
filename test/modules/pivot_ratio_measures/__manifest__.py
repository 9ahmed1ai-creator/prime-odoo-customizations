{
    "name": "Pivot Ratio Measures",
    "version": "18.0.1.0.3",
    "category": "Accounting",
    "summary": "Pivot measures computed as a ratio of two sums (All Discount Rate by Month / Week)",
    "depends": ["web", "account"],
    "data": ["data/fields.xml"],
    "assets": {
        "web.assets_backend_lazy": ["pivot_ratio_measures/static/src/pivot_ratio.js"],
    },
    "installable": True,
    "license": "LGPL-3",
}
