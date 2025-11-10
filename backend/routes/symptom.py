from flask import Blueprint, request, jsonify
from models import db, SymptomLog
from schemas import SymptomLogSchema
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

# ✅ Define ONE Blueprint
symptom_bp = Blueprint('symptoms', __name__, url_prefix='/api/symptoms')

# ✅ Initialize schemas
schema = SymptomLogSchema()
many_schema = SymptomLogSchema(many=True)


# 🟢 GET: Get a single symptom log by ID
@symptom_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_symptom(id):
    user_id = get_jwt_identity()
    symptom = SymptomLog.query.filter_by(id=id, user_id=user_id).first()
    if not symptom:
        return jsonify({"msg": "Symptom log not found"}), 404
    return jsonify(schema.dump(symptom)), 200


# 🟢 GET: List all symptom logs for the current user
@symptom_bp.route('', methods=['GET'])
@jwt_required()
def list_symptoms():
    user_id = get_jwt_identity()
    logs = SymptomLog.query.filter_by(user_id=user_id).all()
    return jsonify(many_schema.dump(logs)), 200


# 🟢 POST: Create a new symptom log
@symptom_bp.route('', methods=['POST'])
@jwt_required()
def create_symptom():
    user_id = get_jwt_identity()
    data = request.get_json()

    # Convert string date to Python date object
    if data.get("date"):
        try:
            data["date"] = datetime.strptime(data["date"], "%Y-%m-%d").date()
        except Exception:
            return jsonify({"msg": "Invalid date format for date"}), 400

    symptom = SymptomLog(user_id=user_id, **data)
    db.session.add(symptom)
    db.session.commit()
    return jsonify(schema.dump(symptom)), 201


# 🟢 PUT: Update an existing symptom log
@symptom_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_symptom(id):
    user_id = get_jwt_identity()
    symptom = SymptomLog.query.filter_by(id=id, user_id=user_id).first()
    if not symptom:
        return jsonify({"msg": "Symptom log not found"}), 404

    data = request.get_json()

    # Convert string date to Python date object
    if data.get("date"):
        try:
            data["date"] = datetime.strptime(data["date"], "%Y-%m-%d").date()
        except Exception:
            return jsonify({"msg": "Invalid date format for date"}), 400

    # Update fields dynamically
    for field in ["date", "category", "symptom_type", "severity", "notes"]:
        if field in data:
            setattr(symptom, field, data[field])

    db.session.commit()
    return jsonify(schema.dump(symptom)), 200


# 🟢 DELETE: Delete a symptom log
@symptom_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_symptom(id):
    user_id = get_jwt_identity()
    symptom = SymptomLog.query.filter_by(id=id, user_id=user_id).first()
    if not symptom:
        return jsonify({"msg": "Symptom log not found"}), 404
    db.session.delete(symptom)
    db.session.commit()
    return jsonify({"msg": "Symptom log deleted"}), 200