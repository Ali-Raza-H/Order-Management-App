from app.data.database import connect
from app.utils.constants import ROLE_ADMIN


def create_user(username, password_hash, role):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),
    )
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()
    return user_id


def get_user_by_id(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT user_id, username, password_hash, role FROM users WHERE user_id = ?",
        (user_id,),
    )
    row = cursor.fetchone()
    conn.close()
    return row


def get_user_by_username(username):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT user_id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    )
    row = cursor.fetchone()
    conn.close()
    return row


def get_users():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, username, role FROM users ORDER BY username ASC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_users_by_role(role):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT user_id, username, role FROM users WHERE role = ? ORDER BY username ASC",
        (role,),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_role(user_id, role):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET role = ? WHERE user_id = ?", (role, user_id))
    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated


def delete_user(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
    conn.commit()
    deleted = cursor.rowcount
    conn.close()
    return deleted


def count_admins():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users WHERE role = ?", (ROLE_ADMIN,))
    (count,) = cursor.fetchone()
    conn.close()
    return count
