from typing import Any, Dict, Optional
from datetime import datetime

from models.report_service import ReportService


class ReportController:
    def __init__(self) -> None:
        self.report_service = ReportService()

    def _get_default_dates(self) -> tuple[str, str]:
        today = datetime.today()
        start_date = today.replace(day=1).strftime("%Y-%m-%d")
        end_date = today.strftime("%Y-%m-%d")
        return start_date, end_date

    def view_summary(
        self, user_id: str, filter_options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        if not user_id:
            return {"success": False, "message": "User ID tidak valid."}

        if not filter_options:
            filter_options = {}

        start_date = filter_options.get("start_date")
        end_date = filter_options.get("end_date")

        if not start_date or not end_date:
            s_def, e_def = self._get_default_dates()
            start_date = start_date or s_def
            end_date = end_date or e_def

        try:
            stats = self.report_service.get_total_income_expense(
                user_id, start_date, end_date
            )
            expense_dist = self.report_service.get_category_distribution(
                user_id, "Expense", start_date, end_date
            )
            income_dist = self.report_service.get_category_distribution(
                user_id, "Income", start_date, end_date
            )
            savings_data = self.report_service.get_savings_progress(
                user_id, start_date, end_date
            )
            transactions = self.report_service.get_filtered_transactions(
                user_id, start_date, end_date
            )

            report_data = {
                "period": {"start": start_date, "end": end_date},
                "statistics": stats,
                "charts": {
                    "expense_by_category": expense_dist,
                    "income_by_category": income_dist,
                },
                "savings_goal": savings_data,
                "transactions_history": transactions,
            }

            return {
                "success": True,
                "message": "Data laporan berhasil diambil.",
                "data": report_data,
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Terjadi kesalahan saat membuat laporan: {str(e)}",
            }
