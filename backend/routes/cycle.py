from flask import Blueprint, request, jsonify
from models import db, CycleLog
from schemas import CycleLogSchema
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

# Define the Blueprint
cycle_bp = Blueprint('cycle', __name__, url_prefix='/api/cycles')

# Initialize schemas
schema = CycleLogSchema()
many_schema = CycleLogSchema(many=True)

# DEBUG: List all cycles for all users (for debugging only, remove in production)
@cycle_bp.route('/debug/all', methods=['GET'])
def debug_list_all_cycles():
    cycles = CycleLog.query.all()
    print(f"[DEBUG] ALL cycles: {cycles}")
    return jsonify(many_schema.dump(cycles))

# GET: Get a single cycle log by ID
@cycle_bp.route('/<int:cycle_id>', methods=['GET'])
@jwt_required()
def get_cycle(cycle_id):
    user_id = get_jwt_identity()
    print(f"[DEBUG] get_cycle user_id={user_id}, cycle_id={cycle_id}")
    cycle = CycleLog.query.filter_by(id=cycle_id, user_id=user_id).first()
    if not cycle:
        return jsonify({"msg": "Cycle log not found"}), 404
    return jsonify(schema.dump(cycle)), 200

# GET: List all cycles for the current user
@cycle_bp.route('', methods=['GET'])
@jwt_required()
def list_cycles():
    user_id = get_jwt_identity()
    cycles = CycleLog.query.filter_by(user_id=user_id).all()
    print(f"[DEBUG] list_cycles user_id={user_id} cycles={cycles}")
    return jsonify(many_schema.dump(cycles))

# POST: Create a new cycle entry
@cycle_bp.route('', methods=['POST'])
@jwt_required()
def create_cycle():
    user_id = get_jwt_identity()
    data = request.get_json()
    print(f"[DEBUG] create_cycle user_id={user_id} data={data}")
    for field in ["start_date", "end_date"]:
        if data.get(field):
            try:
                data[field] = datetime.strptime(data[field], "%Y-%m-%d").date()
            except Exception:
                return jsonify({"msg": f"Invalid date format for {field}"}), 400
    cycle = CycleLog(user_id=user_id, **data)
    db.session.add(cycle)
    db.session.commit()
    print(f"[DEBUG] create_cycle saved: {cycle}")
    return jsonify(schema.dump(cycle)), 201

# PUT: Update an existing cycle entry
@cycle_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_cycle(id):
    user_id = get_jwt_identity()
    cycle = CycleLog.query.filter_by(id=id, user_id=user_id).first_or_404()
    data = request.get_json()
    for field in ["start_date", "end_date"]:
        val = data.get(field)
        if val not in [None, "", "null"]:
            if isinstance(val, str):
                try:
                    data[field] = datetime.strptime(val, "%Y-%m-%d").date()
                except Exception:
                    return jsonify({"msg": f"Invalid date format for {field}"}), 400
        else:
            data.pop(field, None)
    for k, v in data.items():
        setattr(cycle, k, v)
    db.session.commit()
    return jsonify(schema.dump(cycle))

# DELETE: Remove a cycle entry
@cycle_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_cycle(id):
    user_id = get_jwt_identity()
    cycle = CycleLog.query.filter_by(id=id, user_id=user_id).first_or_404()
    db.session.delete(cycle)
    db.session.commit()
    return '', 204