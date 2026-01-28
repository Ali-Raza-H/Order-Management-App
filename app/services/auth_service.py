import bcrypt

from app.config import DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_USERNAME
from app.data.repositories import users_repo
from app.utils.constants import ROLE_ADMIN


def hash_password(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def check_password(password, hashed):
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def ensure_default_admin():
    existing = users_repo.get_user_by_username(DEFAULT_ADMIN_USERNAME)
    if existing:
        return
    password_hash = hash_password(DEFAULT_ADMIN_PASSWORD)
    users_repo.create_user(DEFAULT_ADMIN_USERNAME, password_hash, ROLE_ADMIN)


def verify_user(username, password):
    user = users_repo.get_user_by_username(username)
    if not user:
        return None
    user_id, username, password_hash, role = user
    if check_password(password, password_hash):
        return {"user_id": user_id, "username": username, "role": role}
    return None
