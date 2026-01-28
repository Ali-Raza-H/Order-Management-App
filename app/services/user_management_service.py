from app.services import auth_service
from app.data.repositories import users_repo
from app.utils.constants import ROLE_ADMIN, ROLE_STAFF


ALLOWED_ROLES = {ROLE_ADMIN, ROLE_STAFF}


def list_users(role=None):
    if role:
        rows = users_repo.get_users_by_role(role)
    else:
        rows = users_repo.get_users()
    return [
        {"user_id": user_id, "username": username, "role": user_role}
        for user_id, username, user_role in rows
    ]


def create_user(username, password, confirm_password, role):
    username = (username or "").strip()
    if not username:
        raise ValueError("Username is required.")
    if role not in ALLOWED_ROLES:
        raise ValueError("Invalid role.")
    if len(password or "") < 8:
        raise ValueError("Password must be at least 8 characters.")
    if password != confirm_password:
        raise ValueError("Passwords do not match.")
    existing = users_repo.get_user_by_username(username)
    if existing:
        raise ValueError("Username already exists.")

    password_hash = auth_service.hash_password(password)
    return users_repo.create_user(username, password_hash, role)


def delete_user(user_id):
    user = users_repo.get_user_by_id(user_id)
    if not user:
        raise ValueError("User not found.")
    _user_id, _username, _password_hash, role = user
    if role == ROLE_ADMIN and users_repo.count_admins() <= 1:
        raise ValueError("Cannot delete the last remaining admin.")
    deleted = users_repo.delete_user(user_id)
    if not deleted:
        raise ValueError("Delete failed.")
    return deleted


def update_role(user_id, new_role):
    if new_role not in ALLOWED_ROLES:
        raise ValueError("Invalid role.")
    user = users_repo.get_user_by_id(user_id)
    if not user:
        raise ValueError("User not found.")
    _user_id, _username, _password_hash, current_role = user
    if current_role == new_role:
        return 0
    if current_role == ROLE_ADMIN and new_role != ROLE_ADMIN:
        if users_repo.count_admins() <= 1:
            raise ValueError("Cannot remove the last remaining admin.")
    updated = users_repo.update_role(user_id, new_role)
    if not updated:
        raise ValueError("Role update failed.")
    return updated
