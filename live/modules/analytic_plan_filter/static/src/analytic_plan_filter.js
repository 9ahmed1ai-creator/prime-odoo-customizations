/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { AccountReportFilters } from "@account_reports/components/account_report/filters/filters";

patch(AccountReportFilters.prototype, {
    /**
     * Same as the standard "Accounts" selector, but when one or more plans are
     * chosen in the "Plans" field, only the analytic accounts of those plans
     * (and their sub-plans) are offered.
     */
    getAnalyticAccountsByPlanProps() {
        const props = this.getMultiRecordSelectorProps(
            "account.analytic.account",
            "analytic_accounts_groupby"
        );
        const planIds = this.controller.options.analytic_plans_groupby || [];
        if (planIds.length) {
            props.domain = [["plan_id", "child_of", planIds]];
        }
        return props;
    },
});
