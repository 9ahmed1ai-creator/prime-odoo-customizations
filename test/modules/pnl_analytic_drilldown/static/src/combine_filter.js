/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { AccountReportFilters } from "@account_reports/components/account_report/filters/filters";

patch(AccountReportFilters.prototype, {
    /** "Combine": the accounts chosen here make ONE column (their intersection). */
    getAnalyticCombineProps() {
        const props = this.getMultiRecordSelectorProps(
            "account.analytic.account",
            "combine_accounts"
        );
        props.domain = [
            ["plan_id.x_archived", "=", false],
            ["root_plan_id.x_archived", "=", false],
        ];
        return props;
    },
});
