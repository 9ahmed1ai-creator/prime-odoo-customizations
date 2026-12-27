/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { AccountReportFilters } from "@account_reports/components/account_report/filters/filters";

patch(AccountReportFilters.prototype, {
    /** Plans selector: archived plans are not offered. */
    getAnalyticPlansProps() {
        const props = this.getMultiRecordSelectorProps(
            "account.analytic.plan",
            "analytic_plans_groupby"
        );
        props.domain = [["x_archived", "=", false]];
        return props;
    },

    /**
     * Accounts selector: only accounts of non-archived plans; when one or more
     * plans are chosen above, only the accounts of those plans (and sub-plans).
     */
    getAnalyticAccountsByPlanProps() {
        const props = this.getMultiRecordSelectorProps(
            "account.analytic.account",
            "analytic_accounts_groupby"
        );
        const domain = [
            ["plan_id.x_archived", "=", false],
            ["root_plan_id.x_archived", "=", false],
        ];
        const planIds = this.controller.options.analytic_plans_groupby || [];
        if (planIds.length) {
            domain.push(["plan_id", "child_of", planIds]);
        }
        props.domain = domain;
        return props;
    },
});
