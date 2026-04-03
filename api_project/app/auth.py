from flask import request, jsonify

API_KEYS = {"your_api_key_here"}

def require_api_key(func):
    def wrapper(*args, **kwargs):
        api_key = request.headers.get("Authorization")

        if not api_key:
            return jsonify({"error": "API key missing"}), 401

        if api_key not in API_KEYS:
            return jsonify({"error": "Invalid API key"}), 403

        return func(*args, **kwargs)

    wrapper.__name__ = func.__name__
    return wrapper