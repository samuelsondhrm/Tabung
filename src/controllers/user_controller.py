from typing import Dict, Any
from models.user_model import UserModel
from utils.password_hasher import PasswordHasher

class UserController:
    def register_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        email = user_data.get("email")
        raw_password = user_data.get("password")
        name = user_data.get("name")

        if not email or not raw_password or not name:
            return {"success": False, "message": "Semua kolom wajib diisi."}

        if UserModel.find_by_email(email):
            return {"success": False, "message": "Email sudah terdaftar."}

        # Controller bertanggung jawab memanggil utilitas hashing sebelum data masuk Model
        hashed_password = PasswordHasher.hash_password(raw_password)

        new_user = UserModel.create(email, hashed_password, name)

        if new_user:
            return {
                "success": True, 
                "message": "Registrasi berhasil.", 
                "data": new_user
            }
        
        return {"success": False, "message": "Gagal mendaftarkan user."}

    def login(self, email: str, raw_password: str) -> Dict[str, Any]:
        user = UserModel.find_by_email(email)

        if not user:
            # Return error generik untuk keamanan
            return {"success": False, "message": "Email atau password salah."}

        # Bandingkan raw_password (input) dengan user.password_hash (db)
        is_valid = PasswordHasher.verify_password(raw_password, user.password_hash)

        if is_valid:
            user.mark_login()
            return {
                "success": True, 
                "message": "Login berhasil.", 
                "data": user
            }
        
        return {"success": False, "message": "Email atau password salah."}

    def change_password(self, email: str, old_password: str, new_password: str) -> Dict[str, Any]:
        user = UserModel.find_by_email(email)
        if not user:
             return {"success": False, "message": "User tidak ditemukan."}

        if not PasswordHasher.verify_password(old_password, user.password_hash):
            return {"success": False, "message": "Password lama salah."}

        if len(new_password) < 6:
            return {"success": False, "message": "Password baru minimal 6 karakter."}

        new_hashed = PasswordHasher.hash_password(new_password)

        if user.update_password(new_hashed):
            return {"success": True, "message": "Password berhasil diubah."}
        
        return {"success": False, "message": "Gagal mengubah password."}