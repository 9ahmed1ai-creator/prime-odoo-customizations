/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { AnalyticDistribution } from "@analytic/components/analytic_distribution/analytic_distribution";

/**
 * Distribution popup: each line shows "Analytic plan" first and then
 * "Analytic account", limited to the chosen plan. No account can be picked
 * before a plan is chosen.
 */
patch(AnalyticDistribution.prototype, {
    planFirstColumns(record) {
        return this.allPlans.map((p) => p.column_name).filter((c) => c in record.fields);
    },

    planFirstLinePlan(line, record) {
        if (line.chosenPlan) {
            return line.chosenPlan;
        }
        for (const col of this.planFirstColumns(record)) {
            if (record.data[col]) {
                return col;
            }
        }
        return "";
    },

    planFirstOtherPlans(line, record) {
        const current = this.planFirstLinePlan(line, record);
        const out = [];
        for (const plan of this.allPlans) {
            const col = plan.column_name;
            if (col !== current && record.data[col]) {
                const v = record.data[col];
                out.push(plan.name + ": " + (v.display_name || (Array.isArray(v) ? v[1] : "")));
            }
        }
        return out;
    },

    async planFirstSetPlan(line, record, column) {
        const changes = {};
        for (const col of this.planFirstColumns(record)) {
            if (col !== column && record.data[col]) {
                changes[col] = false;
            }
        }
        line.chosenPlan = column || "";
        if (Object.keys(changes).length) {
            await record.update(changes);
        }
    },
});
