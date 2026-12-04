"""Authentication helpers for administrator-only endpoints."""
from functools import wraps
from flask import jsonify, session

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return jsonify({"error": "Please log in as administrator."}), 401
        return fn(*args, **kwargs)
    return wrapper
