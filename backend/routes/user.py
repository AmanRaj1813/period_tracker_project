
from flask import Blueprint, request, jsonify, current_app
user_bp = Blueprint('user', __name__, url_prefix='/api')
from extensions import db
from models import User
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import os
from werkzeug.utils import secure_filename
from sqlalchemy.exc import SQLAlchemyError
import secrets
from datetime import datetime, timedelta
from flask_mail import Message


@user_bp.route('/forgot-password/', methods=['POST'])
def forgot_password():
    data = request.get_json() or {}
    email = data.get('email')
    if not email:
        return jsonify({'msg': 'Email required'}), 400
    user = User.query.filter_by(email=email).first()
    if not user:
        # Don't reveal if email is registered
        return jsonify({'msg': 'If this email is registered, a reset link has been sent.'}), 200
    # Generate token and expiry
    token = secrets.token_urlsafe(32)
    user.reset_token = token
    user.reset_token_expiry = datetime.utcnow() + timedelta(hours=1)
    db.session.commit()
    # Send email
    try:
        mail = current_app.extensions.get('mail')
        if mail:
            reset_url = f"http://localhost:5173/reset-password?token={token}"
            msg = Message(
                subject="Password Reset Request",
                recipients=[user.email],
                body=f"Hi {user.username},\n\nTo reset your password, click the link below (valid for 1 hour):\n{reset_url}\n\nIf you did not request this, ignore this email."
            )
            mail.send(msg)
    except Exception as e:
        current_app.logger.error(f"Failed to send reset email: {e}")
    return jsonify({'msg': 'If this email is registered, a reset link has been sent.'}), 200

# ----------------------- RESET PASSWORD -----------------------
@user_bp.route('/reset-password/', methods=['POST'])
def reset_password():
    data = request.get_json() or {}
    token = data.get('token')
    new_password = data.get('password')
    if not token or not new_password:
        return jsonify({'msg': 'Token and new password required'}), 400
    user = User.query.filter_by(reset_token=token).first()
    if not user or not user.reset_token_expiry or user.reset_token_expiry < datetime.utcnow():
        return jsonify({'msg': 'Invalid or expired token'}), 400
    user.set_password(new_password)
    user.reset_token = None
    user.reset_token_expiry = None
    db.session.commit()
    return jsonify({'msg': 'Password reset successful'}), 200

# ----------------------- DASHBOARD DATA -----------------------
@user_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def dashboard_data():
    try:
        user_id = get_jwt_identity()
        from models import CycleLog, SymptomLog, MedicationReminder
        from collections import Counter
        from datetime import timedelta
 
        cycles = CycleLog.query.filter_by(user_id=user_id).order_by(CycleLog.start_date).all()
 
        cycleLogs = [
            {
                "id": c.id,
                "start_date": c.start_date.strftime("%Y-%m-%d"),
                "end_date": c.end_date.strftime("%Y-%m-%d") if c.end_date else None,
                "flow_intensity": c.flow_intensity,
                "notes": c.notes,
                "date": c.start_date.strftime("%Y-%m-%d"),
                "length": ((c.end_date - c.start_date).days + 1) if c.end_date else None,
            }
            for c in cycles
        ]
 
        symptoms = SymptomLog.query.filter_by(user_id=user_id).all()
        symptoms_list = [
            {
                "date": s.date.strftime("%Y-%m-%d"),
                "symptom_type": s.symptom_type,
                "category": s.category,
                "severity": s.severity,
                "notes": s.notes,
            }
            for s in symptoms
        ]
 
        reminders = MedicationReminder.query.filter_by(user_id=user_id).all()
        reminders_list = [
            f"{r.name} at {r.time.strftime('%H:%M')} ({r.frequency}) from {r.start_date.strftime('%Y-%m-%d')}"
            for r in reminders
        ]
 
        completed_cycles = [c for c in cycles if c.end_date]
        if completed_cycles:
            cycle_lengths = [(c.end_date - c.start_date).days + 1 for c in completed_cycles]
            avg_cycle = round(sum(cycle_lengths) / len(cycle_lengths))
            last_cycle = completed_cycles[-1]
            next_period = last_cycle.end_date + timedelta(days=avg_cycle)
            ovulationPeriod = (next_period - timedelta(days=14)).strftime('%Y-%m-%d')
        else:
            avg_cycle, next_period, ovulationPeriod = None, None, None
 
        if symptoms:
            most_common_symptom = Counter([s.symptom_type for s in symptoms]).most_common(1)[0][0]
        else:
            most_common_symptom = None
 
        insights = []
        if avg_cycle:
            insights.append(f"Average cycle length: {avg_cycle} days")
        if most_common_symptom:
            insights.append(f"Most common symptom: {most_common_symptom}")
        if ovulationPeriod:
            insights.append(f"Ovulation: {ovulationPeriod}")
 
        return jsonify({
            "cycleLogs": cycleLogs,
            "cycleLength": avg_cycle,
            "lastPeriod": completed_cycles[-1].end_date.strftime("%Y-%m-%d") if completed_cycles else None,
            "nextPeriod": next_period.strftime("%Y-%m-%d") if next_period else None,
            "ovulationPeriod": ovulationPeriod,
            "symptoms": symptoms_list,
            "reminders": reminders_list,
            "insights": insights,
        }), 200
 
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"Database error in /dashboard: {str(e)}")
        return jsonify({'msg': 'Database error occurred'}), 500
    except Exception as e:
        current_app.logger.error(f"Error in /dashboard: {str(e)}")
        return jsonify({'msg': 'Internal server error'}), 500
 
 
# ----------------------- PROFILE PHOTO UPLOAD -----------------------
@user_bp.route('/users/profile-photo', methods=['POST'])
@jwt_required()
def upload_profile_photo():
    try:
        if 'file' not in request.files:
            return jsonify({'msg': 'No file part'}), 400
        file = request.files['file']
        if file.filename == '':
            return jsonify({'msg': 'No selected file'}), 400
 
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({'msg': 'User not found'}), 404
 
        filename = secure_filename(file.filename)
        upload_folder = os.path.join(current_app.root_path, '..', 'hersync-main', 'public', 'profile_photos')
        os.makedirs(upload_folder, exist_ok=True)
 
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)
 
        user.profile_photo = f'/profile_photos/{filename}'
        db.session.commit()
        return jsonify({'profilePhoto': user.profile_photo}), 200
 
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB error in upload_profile_photo: {e}")
        return jsonify({'msg': 'Database error occurred'}), 500
    except Exception as e:
        current_app.logger.error(f"Error in upload_profile_photo: {e}")
        return jsonify({'msg': 'Internal server error'}), 500
 
 
# ----------------------- REMOVE PROFILE PHOTO -----------------------
@user_bp.route('/users/profile-photo', methods=['DELETE'])
@jwt_required()
def remove_profile_photo():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({'msg': 'User not found'}), 404
 
        user.profile_photo = None
        db.session.commit()
        return jsonify({'profilePhoto': None}), 200
 
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB error in remove_profile_photo: {e}")
        return jsonify({'msg': 'Database error occurred'}), 500
    except Exception as e:
        current_app.logger.error(f"Error in remove_profile_photo: {e}")
        return jsonify({'msg': 'Internal server error'}), 500
 
# ----------------------- REGISTER -----------------------
@user_bp.route('/register/', methods=['POST'])
def register():
    try:
        data = request.get_json() or {}
 
        # Check for missing fields
        required_fields = ['username', 'email', 'password']
        missing = [f for f in required_fields if not data.get(f)]
        if missing:
            return jsonify({'msg': f'Missing fields: {", ".join(missing)}'}), 400
 
        username = data['username'].strip()
        email = data['email'].strip()
        password = data['password']
 
        # Validate email format
        if "@" not in email or "." not in email:
            return jsonify({'msg': 'Invalid email format'}), 400
 
        # Check if username already exists
        if User.query.filter_by(username=username).first():
            return jsonify({'msg': 'Username already exists'}), 400
 
        # Check if email already exists
        if User.query.filter_by(email=email).first():
            return jsonify({'msg': 'Email already registered'}), 400
 
        # Create and store new user
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
 
        return jsonify({'msg': 'User registered successfully'}), 201
 
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB error in register: {e}")
        return jsonify({'msg': 'Database error occurred'}), 500
 
    except Exception as e:
        current_app.logger.error(f"Error in register: {e}")
        return jsonify({'msg': 'Internal server error'}), 500
 
 
# ----------------------- LOGIN -----------------------
@user_bp.route('/login/', methods=['POST'])
def login():
    try:
        data = request.get_json() or {}
        identifier = data.get('username') or data.get('email')
        password = data.get('password')
 
        if not identifier or not password:
            return jsonify({'msg': 'Missing username/email or password'}), 400
 
        user = User.query.filter((User.username == identifier) | (User.email == identifier)).first()
        if not user or not user.check_password(password):
            return jsonify({'msg': 'Invalid credentials'}), 401
 
        access_token = create_access_token(identity=str(user.id))
        return jsonify({
            'access_token': access_token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        }), 200
 
    except SQLAlchemyError as e:
        current_app.logger.error(f"DB error in login: {e}")
        return jsonify({'msg': 'Database error occurred'}), 500
    except Exception as e:
        current_app.logger.error(f"Error in login: {e}")
        return jsonify({'msg': 'Internal server error'}), 500


# ----------------------- VALIDATE CREDENTIALS (no token issued) -----------------------
@user_bp.route('/login/validate', methods=['POST'])
def validate_login():
    try:
        data = request.get_json() or {}
        identifier = data.get('username') or data.get('email')
        password = data.get('password')

        if not identifier or not password:
            return jsonify({'msg': 'Missing username/email or password'}), 400

        user = User.query.filter((User.username == identifier) | (User.email == identifier)).first()
        if not user or not user.check_password(password):
            return jsonify({'msg': 'Invalid credentials'}), 401

        # Credentials valid — do not create/return tokens here
        return jsonify({'msg': 'Credentials valid', 'user': {'id': user.id, 'username': user.username, 'email': user.email}}), 200

    except SQLAlchemyError as e:
        current_app.logger.error(f"DB error in validate_login: {e}")
        return jsonify({'msg': 'Database error occurred'}), 500
    except Exception as e:
        current_app.logger.error(f"Error in validate_login: {e}")
        return jsonify({'msg': 'Internal server error'}), 500