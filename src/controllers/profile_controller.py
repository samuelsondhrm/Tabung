from typing import Any, Dict
from models.profile_model import ProfileModel


class ProfileController:
    def get_profile_data(self, user_id: str) -> Dict[str, Any]:
        if not user_id:
            return {"success": False, "message": "User ID tidak valid."}

        profile = ProfileModel.get_profile(user_id)
        if profile:
            return {
                "success": True,
                "message": "Data profile ditemukan.",
                "data": profile,
            }
        return {"success": False, "message": "Gagal mengambil data profil."}

    def set_monthly_budget(self, user_id: str, amount: float) -> Dict[str, Any]:
        if amount < 0:
            return {"success": False, "message": "Budget tidak boleh negatif."}

        if ProfileModel.update_targets(user_id, budget=amount):
            return {"success": True, "message": "Budget bulanan berhasil disimpan."}
        return {"success": False, "message": "Gagal menyimpan budget."}

    def set_savings_goal(self, user_id: str, amount: float) -> Dict[str, Any]:
        if amount < 0:
            return {"success": False, "message": "Goal tidak boleh negatif."}

        if ProfileModel.update_targets(user_id, savings=amount):
            return {"success": True, "message": "Target tabungan berhasil disimpan."}

        return {"success": False, "message": "Gagal menyimpan target."}

    def add_financial_account(
        self, user_id: str, account_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        name = account_data.get("name")
        acc_type = account_data.get("type")
        balance = account_data.get("balance", 0.0)
        acc_number = account_data.get("account_number")

        if not name or not acc_type:
            return {"success": False, "message": "Nama dan Tipe akun wajib diisi."}

        if ProfileModel.add_account(user_id, name, acc_type, balance, acc_number):
            return {"success": True, "message": "Akun keuangan berhasil ditambahkan."}

        return {"success": False, "message": "Gagal menambahkan akun."}
