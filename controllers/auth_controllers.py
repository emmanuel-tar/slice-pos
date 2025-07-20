# controllers/auth_controller.py

from models.user_model import find_user_by_username

def authenticate_user(username, password):
    user = find_user_by_username(username)
    if user:
        stored_username, stored_password, role = user[1], user[2], user[3]
        if password == stored_password:
            return {
                "username": stored_username,
                "role": role
            }
    return None
