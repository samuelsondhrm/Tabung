from typing import Any, Dict, Optional, TypedDict, List
from datetime import datetime, timedelta

from models.report_service import ReportService, StatisticsInfo, ChartData
from models.goal_budget_model import GoalBudgetModel, CategoryBudget, SavingGoal


class PeriodInfo(TypedDict):
    start: str
    end: str


class ChartsInfo(TypedDict):
    expense_by_category: List[ChartData]


class BudgetInfo(TypedDict):
    monthly_budget: float
    total_expense: float
    category_budgets: List[CategoryBudget]


class SavingsInfo(TypedDict):
    total_target: float
    current_savings: float
    goals_list: List[SavingGoal]


class ReportData(TypedDict):
    period: PeriodInfo
    statistics: StatisticsInfo
    previous_statistics: StatisticsInfo
    charts: ChartsInfo
    budget_info: BudgetInfo
    savings_info: SavingsInfo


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
            # 1. Ambil Statistik Transaksi (Aktual)
            stats = self.report_service.get_total_income_expense(
                user_id, start_date, end_date
            )
            prev_end = datetime.today().replace(day=1) - timedelta(days=1)
            prev_stats = self.report_service.get_total_income_expense(
                user_id,
                prev_end.replace(day=1).strftime("%Y-%m-%d"),
                prev_end.strftime("%Y-%m-%d"),
            )
            expense_dist = self.report_service.get_category_distribution(
                user_id, "Expense", start_date, end_date
            )

            # 2. Ambil Data Budget & Goals (Target)
            category_budgets = GoalBudgetModel.get_budgets(user_id)
            saving_goals = GoalBudgetModel.get_goals(user_id)

            total_budget_target = sum(b.limit_amount for b in category_budgets)
            total_saving_target = sum(g.target_amount for g in saving_goals)
            current_total_savings = sum(g.current_amount for g in saving_goals)

            report_data: ReportData = {
                "period": {"start": start_date, "end": end_date},
                "statistics": stats,
                "previous_statistics": prev_stats,
                "charts": {
                    "expense_by_category": expense_dist,
                },
                "budget_info": {
                    "monthly_budget": total_budget_target,
                    "total_expense": stats["total_expense"],
                    "category_budgets": category_budgets,
                },
                "savings_info": {
                    "total_target": total_saving_target,
                    "current_savings": current_total_savings,
                    "goals_list": saving_goals,
                },
            }

            return {"success": True, "data": report_data}

        except Exception as e:
            return {
                "success": False,
                "message": f"Terjadi kesalahan saat membuat laporan: {str(e)}",
            }
