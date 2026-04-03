from flask import Blueprint, jsonify, request
from .auth import require_api_key
from .database import get_all_students, add_student

main = Blueprint("main", __name__)

@main.route("/api/data")
@require_api_key
def get_data():
    data = get_all_students()
    return jsonify(data)

@main.route("/api/add", methods=["POST"])
@require_api_key
def add_data():
    new_data = request.json
    student = add_student(new_data)
    return jsonify(student)