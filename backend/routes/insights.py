from flask import Blueprint, jsonify
from models import HealthInsight, CycleLog, SymptomLog
from schemas import HealthInsightSummarySchema, HealthInsightPredictionSchema
from flask_jwt_extended import jwt_required, get_jwt_identity
from collections import Counter
from datetime import datetime, timedelta
 
# Define the Blueprint with a clear name
insights_bp = Blueprint('insights', __name__, url_prefix='/api/insights')
 
# Initialize schemas
summary_schema = HealthInsightSummarySchema()
prediction_schema = HealthInsightPredictionSchema()
 
 
# GET: Return the latest health insight summary for the user
@insights_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_summary():
    user_id = get_jwt_identity()
    # Get all cycles for user
    cycles = CycleLog.query.filter_by(user_id=user_id).order_by(CycleLog.start_date).all()
    if not cycles or len(cycles) < 1:
        return jsonify({}), 200
    # Next period prediction: after last cycle's end + avg cycle length
    completed_cycles = [c for c in cycles if c.end_date]
    if completed_cycles:
        cycle_lengths = [
            (c.end_date - c.start_date).days + 1 for c in completed_cycles
        ]
        avg_cycle = round(sum(cycle_lengths) / len(cycle_lengths))
        last_cycle = completed_cycles[-1]
        next_cycle_start = last_cycle.end_date + timedelta(days=avg_cycle)
    else:
        avg_cycle = 28
        next_cycle_start = None
 
    # Most common symptom
    symptoms = SymptomLog.query.filter_by(user_id=user_id).all()
    if symptoms:
        symptom_types = [s.symptom_type for s in symptoms]
        most_common_symptom = Counter(symptom_types).most_common(1)[0][0]
    else:
        most_common_symptom = None
 
    summary = {
        "next_cycle_start": next_cycle_start.strftime("%Y-%m-%d") if next_cycle_start else None,
        "average_cycle": avg_cycle,
        "most_common_symptom": most_common_symptom,
    }
    return jsonify(summary), 200
 
 
# GET: Return the latest health insight predictions for the user
@insights_bp.route('/predictions', methods=['GET'])
@jwt_required()
def get_predictions():
    user_id = get_jwt_identity()
    # Get all cycles for user
    cycles = CycleLog.query.filter_by(user_id=user_id).order_by(CycleLog.start_date).all()
    if not cycles or len(cycles) < 1:
        return jsonify({}), 200
    completed_cycles = [c for c in cycles if c.end_date]
    if completed_cycles:
        cycle_lengths = [
            (c.end_date - c.start_date).days + 1 for c in completed_cycles
        ]
        avg_cycle = round(sum(cycle_lengths) / len(cycle_lengths))
        last_cycle = completed_cycles[-1]
        # Ovulation: 14 days before next period
        next_cycle_start = last_cycle.end_date + timedelta(days=avg_cycle)
        ovulation_date = next_cycle_start - timedelta(days=14)
        fertile_window = f"{(ovulation_date - timedelta(days=2)).strftime('%Y-%m-%d')} to {(ovulation_date + timedelta(days=2)).strftime('%Y-%m-%d')}"
    else:
        avg_cycle = 28
        next_cycle_start = None
        ovulation_date = None
        fertile_window = None
 
    pred = {
        "ovulation_date": ovulation_date.strftime("%Y-%m-%d") if ovulation_date else None,
        "fertile_window": fertile_window,
        "next_cycle_start": next_cycle_start.strftime("%Y-%m-%d") if next_cycle_start else None,
    }
    return jsonify(pred), 200