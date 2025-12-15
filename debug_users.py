import sqlite3
import bcrypt
from database import get_db_connection

def debug_users():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    print("--- USERS IN DB ---")
    cursor.execute("SELECT id, username, role, is_active FROM users")
    users = cursor.fetchall()
    for u in users:
        print(dict(u))
        
    print("\n--- RESETTING ADMIN PASSWORD ---")
    password = "admin".encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password, salt)
    
    # Update if exists, Insert if not
    cursor.execute("SELECT * FROM users WHERE username='admin'")
    if cursor.fetchone():
        cursor.execute("UPDATE users SET password_hash=? WHERE username='admin'", (hashed,))
        print("Updated existing admin password to 'admin'")
    else:
        cursor.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", ('admin', hashed, 'admin'))
        print("Created new admin user with password 'admin'")
        
    conn.commit()
    conn.close()

if __name__ == "__main__":
    debug_users()
