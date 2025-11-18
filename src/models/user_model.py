from datetime import datetime
from typing import Optional
import uuid
from src.models.database import db

class UserModel:
    def __init__(
        self, 
        user_id: str, 
        email: str, 
        password_hash: str, 
        name: str, 
        is_verified: bool = False, 
        is_default: bool = False, 
        created_at: Optional[datetime] = None, # Menggunakan Optional
        updated_at: Optional[datetime] = None,
        verified_at: Optional[datetime] = None, 
        last_login_at: Optional[datetime] = None
    ) -> None:
        self.user_id = user_id
        self.email = email
        self.password_hash = password_hash
        self.name = name
        self.is_verified = is_verified
        self.is_default = is_default
        self.created_at = created_at
        self.updated_at = updated_at
        self.verified_at = verified_at
        self.last_login_at = last_login_at

    @staticmethod
    def _parse_datetime(value: str | None) -> Optional[datetime]:
        # Helper untuk mengubah string dari SQLite kembali menjadi object datetime.
        if value:
            try:
                return datetime.fromisoformat(value)
            except ValueError:
                return None
        return None

    @staticmethod
    def create(email: str, password_hash: str, name: str) -> Optional["UserModel"]:
        user_id = str(uuid.uuid4())
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # is_verified default 0 (False), is_default default 0 (False)
            cursor.execute("""
                INSERT INTO users (user_id, email, password_hash, name, created_at, is_verified, is_default)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, 0, 0)
            """, (user_id, email, password_hash, name))
            conn.commit()
            
            return UserModel(
                user_id=user_id, 
                email=email, 
                password_hash=password_hash, 
                name=name, 
                created_at=datetime.now()
            )
        except Exception as e:
            print(f"Error creating user: {e}")
            return None
        finally:
            conn.close()

    @staticmethod
    def find_by_email(email: str) -> Optional["UserModel"]:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            row = cursor.fetchone()
        finally:
            conn.close()
        
        if row:
            return UserModel(
                user_id=row[0], 
                email=row[1], 
                password_hash=row[2], 
                name=row[3],
                is_verified=bool(row[4]), 
                is_default=bool(row[5]), 
                created_at=UserModel._parse_datetime(row[6]), 
                verified_at=UserModel._parse_datetime(row[7]), 
                updated_at=UserModel._parse_datetime(row[8]), 
                last_login_at=UserModel._parse_datetime(row[9])
            )
        return None

    def verify(self) -> None:
        # Menandai akun sebagai terverifikasi (Algo-001 & Q-001)
        conn = db.get_connection()
        cursor = conn.cursor()
        now = datetime.now()
        
        try:
            cursor.execute("""
                UPDATE users 
                SET is_verified = 1, verified_at = ?, updated_at = ? 
                WHERE user_id = ?
            """, (now, now, self.user_id))
            conn.commit()
            
            # Update state object saat ini
            self.is_verified = True
            self.verified_at = now
            self.updated_at = now
        finally:
            conn.close()

    def mark_login(self) -> None:
        conn = db.get_connection()
        cursor = conn.cursor()
        now = datetime.now()
        
        try:
            cursor.execute("""
                UPDATE users 
                SET last_login_at = ?, updated_at = ? 
                WHERE user_id = ?
            """, (now, now, self.user_id))
            conn.commit()
            
            self.last_login_at = now
        finally:
            conn.close()

    def change_password(self, new_hash: str) -> bool:
        if self.password_hash == new_hash:
            return False 
            
        conn = db.get_connection()
        cursor = conn.cursor()
        now = datetime.now()
        
        try:
            cursor.execute("""
                UPDATE users 
                SET password_hash = ?, updated_at = ? 
                WHERE user_id = ?
            """, (new_hash, now, self.user_id))
            conn.commit()
            
            self.password_hash = new_hash
            return True
        finally:
            conn.close()

    def rename(self, new_name: str) -> None:
        if self.name == new_name:
            return
            
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("UPDATE users SET name = ? WHERE user_id = ?", (new_name, self.user_id))
            conn.commit()
            self.name = new_name
        finally:
            conn.close()