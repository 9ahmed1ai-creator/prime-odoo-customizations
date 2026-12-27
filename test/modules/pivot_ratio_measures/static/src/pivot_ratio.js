/** @odoo-module **/
// Pivot measures shown as a ratio of two sums instead of a plain sum.
// For each cell (and every total) the value is  sum(numerator) / sum(denominator) * 100,
// so the grand total is the rate of the whole period, not the sum of the monthly rates.
//
// "period" limits a measure to cells grouped by that date granularity (any date field):
//   month -> shown only in cells grouped by month (and not by week), blank otherwise
//   week  -> shown only in cells grouped by week, blank otherwise
import { patch } from "@web/core/utils/patch";
import { PivotModel } from "@web/views/pivot/pivot_model";

const RATIO_MEASURES = {
    "account.move": {
        x_all_discount_rate: { fields: ["x_net_disc", "x_net_base"] },
        x_all_discount_rate_month: { fields: ["x_net_disc", "x_net_base"], period: "month" },
        x_all_discount_rate_week: { fields: ["x_net_disc", "x_net_base"], period: "week" },
    },
};

function cellGranularity(group) {
    let month = false;
    let week = false;
    for (const key of Object.keys(group)) {
        if (key.endsWith(":week")) {
            week = true;
        } else if (key.endsWith(":month")) {
            month = true;
        }
    }
    return { month: month && !week, week };
}

patch(PivotModel.prototype, {
    _activeRatioMeasures(config) {
        const metaData = (config && config.metaData) || this.metaData;
        const ratios = RATIO_MEASURES[metaData.resModel] || {};
        return Object.entries(ratios).filter(([measure]) =>
            metaData.activeMeasures.includes(measure)
        );
    },
    _getMeasureSpecs(config) {
        const specs = super._getMeasureSpecs(...arguments);
        for (const [, def] of this._activeRatioMeasures(config)) {
            for (const fieldName of def.fields) {
                if (!specs.some((spec) => spec.split(":")[0] === fieldName)) {
                    specs.push(`${fieldName}:sum`);
                }
            }
        }
        return specs;
    },
    _getMeasurements(group, config) {
        const measurements = super._getMeasurements(...arguments);
        const ratios = this._activeRatioMeasures(config);
        if (!ratios.length) {
            return measurements;
        }
        const granularity = cellGranularity(group);
        for (const [measure, def] of ratios) {
            if (def.period && !granularity[def.period]) {
                measurements[measure] = undefined;
                continue;
            }
            const [numerator, denominator] = def.fields;
            const num = group[numerator] || 0;
            const den = group[denominator] || 0;
            measurements[measure] = den ? (num * 100) / den : 0;
        }
        return measurements;
    },
});
