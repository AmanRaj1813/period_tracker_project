from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import Feedback
from schemas import FeedbackSchema

feedback_bp = Blueprint('feedback', __name__, url_prefix='/api/feedback')

@feedback_bp.route('/', methods=['POST'])
@jwt_required(optional=True)
def submit_feedback():
    data = request.get_json() or {}
    feedback_text = data.get('feedback')
    user_id = get_jwt_identity()
    if not feedback_text:
        return jsonify({'msg': 'Feedback is required'}), 400
    feedback = Feedback(user_id=user_id, feedback=feedback_text)
    db.session.add(feedback)
    db.session.commit()
    return FeedbackSchema().jsonify(feedback), 201
