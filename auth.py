import sqlite3
import bcrypt
from database import get_db_connection

class Auth:
    def __init__(self):
        self.current_user = None

    def login(self, username, password):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ? AND is_active = 1", (username,))
        user = cursor.fetchone()
        conn.close()

        if user:
            stored_hash = user['password_hash']
            if isinstance(stored_hash, str):
                stored_hash = stored_hash.encode('utf-8')
            
            if bcrypt.checkpw(password.encode('utf-8'), stored_hash):
                self.current_user = {
                    'id': user['id'],
                    'username': user['username'],
                    'role': user['role']
                }
                return True, "Login successful"
        
        return False, "Invalid username or password"

    def logout(self):
        self.current_user = None

    def get_current_user_role(self):
        if self.current_user:
            return self.current_user['role']
        return None

# Global auth instance
auth_manager = Auth()
