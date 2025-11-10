
from flask import Blueprint, request, jsonify, current_app
from models import db, MedicationReminder, User
from schemas import MedicationReminderSchema
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_mail import Message

# Define the Blueprint with a clear name
reminder_bp = Blueprint('med_reminders', __name__, url_prefix='/api/reminders/medications')

# Initialize schemas
schema = MedicationReminderSchema()
many_schema = MedicationReminderSchema(many=True)

# GET: Get a single medication reminder by ID
@reminder_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_reminder(id):
    user_id = get_jwt_identity()
    reminder = MedicationReminder.query.filter_by(id=id, user_id=user_id).first()
    if not reminder:
        return jsonify({'msg': 'Medication reminder not found'}), 404
    return jsonify(schema.dump(reminder)), 200

# PUT: Update a medication reminder
@reminder_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_reminder(id):
    user_id = get_jwt_identity()
    reminder = MedicationReminder.query.filter_by(id=id, user_id=user_id).first()
    if not reminder:
        return jsonify({'msg': 'Medication reminder not found'}), 404
    data = request.get_json()
    from datetime import datetime
    # Convert string fields to Python objects
    for field, fmt, typ in [
        ("start_date", "%Y-%m-%d", "date"),
        ("end_date", "%Y-%m-%d", "date"),
        ("time", "%H:%M", "time")
    ]:
        if data.get(field):
            try:
                if typ == "date":
                    data[field] = datetime.strptime(data[field], fmt).date()
                elif typ == "time":
                    data[field] = datetime.strptime(data[field], fmt).time()
            except Exception:
                return jsonify({"msg": f"Invalid format for {field}"}), 400
    # Update fields
    for field in ["name", "dosage", "time", "frequency", "start_date", "end_date", "category", "tags"]:
        if field in data:
            setattr(reminder, field, data[field])
    db.session.commit()
    return jsonify(schema.dump(reminder)), 200


# GET: List all medication reminders for the current user
@reminder_bp.route('', methods=['GET'])
@jwt_required()
def list_reminders():
    user_id = get_jwt_identity()
    items = MedicationReminder.query.filter_by(user_id=user_id).all()
    return jsonify(many_schema.dump(items))
 
# POST: Create a new medication reminder
@reminder_bp.route('', methods=['POST'])
@jwt_required()
def create_reminder():
    user_id = get_jwt_identity()
    data = request.get_json()
    from datetime import datetime, time
    # Convert string fields to Python objects
    for field, fmt, typ in [
        ("start_date", "%Y-%m-%d", "date"),
        ("end_date", "%Y-%m-%d", "date"),
        ("time", "%H:%M", "time")
    ]:
        if data.get(field):
            try:
                if typ == "date":
                    data[field] = datetime.strptime(data[field], fmt).date()
                elif typ == "time":
                    data[field] = datetime.strptime(data[field], fmt).time()
            except Exception:
                return jsonify({"msg": f"Invalid format for {field}"}), 400

    reminder = MedicationReminder(user_id=user_id, **data)
    db.session.add(reminder)
    db.session.commit()

    # Always create a unique notification for this medication reminder
    from models import Notification
    from datetime import datetime
    notif_msg = f"Medication Reminder: {reminder.name} at {reminder.time.strftime('%H:%M')} (ID: {reminder.id})"
    notification = Notification(
        user_id=user_id,
        message=notif_msg,
        type='reminder',
        scheduled_for=datetime.combine(reminder.start_date, reminder.time),
        is_read=False
    )
    db.session.add(notification)
    db.session.commit()

    # Send email to user for this medication reminder
    user = User.query.get(user_id)
    try:
        mail = current_app.extensions.get('mail')
        if mail and user and user.email:
            msg = Message(
                subject="Medication Reminder Added",
                recipients=[user.email],
                body=f"Hi {user.username},\n\nA new medication reminder has been added: {reminder.name} at {reminder.time.strftime('%H:%M')} starting from {reminder.start_date.strftime('%Y-%m-%d')}.\n\n- HerSync Team"
            )
            mail.send(msg)
    except Exception as e:
        print(f"Failed to send medication reminder email: {e}")

    return jsonify(schema.dump(reminder)), 201
## Removed /send_test_email and /send_period_prediction_emails endpoints (email-related)


    # Utility: Send ovulation prediction email the day before predicted ovulation
    @reminder_bp.route('/send_ovulation_prediction_emails', methods=['POST'])
    @jwt_required()
    def send_ovulation_prediction_emails():
        from datetime import date, timedelta
        from models import User, HealthInsight
        from flask_mail import Message
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user or not user.email:
            return jsonify({"sent": 0, "msg": "No valid user or email found."}), 400
        insight = HealthInsight.query.filter_by(user_id=user.id).order_by(HealthInsight.generated_on.desc()).first()
        if not insight or not insight.predicted_ovulation:
            return jsonify({"sent": 0, "msg": "No ovulation prediction found."}), 400
        if insight.predicted_ovulation == date.today() + timedelta(days=1):
            # Create notification
            from models import Notification
            from datetime import datetime
            notif_msg = f"Ovulation Prediction: You are expected to ovulate tomorrow."
            notification = Notification(
                user_id=user.id,
                message=notif_msg,
                type='ovulation',
                scheduled_for=datetime.now(),
                is_read=False
            )
            db.session.add(notification)
            db.session.commit()
            try:
                mail = current_app.extensions.get('mail')
                if mail:
                    msg = Message(
                        subject="Ovulation Prediction: Care Tips for Tomorrow",
                        recipients=[user.email],
                        body=f"Hi {user.username},\n\nYou are expected to ovulate tomorrow. Please take care and track your symptoms.\n\n- HerSync Team"
                    )
                    mail.send(msg)
                    return jsonify({"sent": 1, "msg": "Email and notification sent."}), 200
            except Exception as e:
                print(f"Failed to send ovulation prediction email: {e}")
                return jsonify({"sent": 0, "msg": "Failed to send email, notification created."}), 500
        else:
            return jsonify({"sent": 0, "msg": "Tomorrow is not your predicted ovulation day."}), 200


    # Utility: Send email if user's period is not on track (irregular cycle detection)
    @reminder_bp.route('/send_irregular_cycle_emails', methods=['POST'])
    @jwt_required()
    def send_irregular_cycle_emails():
        from datetime import date
        from models import User, CycleLog
        from flask_mail import Message
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user or not user.email:
            return jsonify({"sent": 0, "msg": "No valid user or email found."}), 400
        cycles = CycleLog.query.filter_by(user_id=user.id).order_by(CycleLog.start_date).all()
        completed_cycles = [c for c in cycles if c.end_date]
        if len(completed_cycles) < 2:
            return jsonify({"sent": 0, "msg": "Not enough cycles to detect irregularity."}), 400
        cycle_lengths = [(c.end_date - c.start_date).days + 1 for c in completed_cycles[:-1]]
        avg_cycle = round(sum(cycle_lengths) / len(cycle_lengths))
        last_cycle = completed_cycles[-1]
        last_length = (last_cycle.end_date - last_cycle.start_date).days + 1
        # Consider irregular if last cycle deviates by >5 days from average
        if abs(last_length - avg_cycle) > 5:
            # Create notification
            from models import Notification
            from datetime import datetime
            notif_msg = f"Irregular Cycle Alert: Last cycle was {last_length} days, avg is {avg_cycle} days."
            notification = Notification(
                user_id=user.id,
                message=notif_msg,
                type='irregular_cycle',
                scheduled_for=datetime.now(),
                is_read=False
            )
            db.session.add(notification)
            db.session.commit()
            try:
                mail = current_app.extensions.get('mail')
                if mail:
                    msg = Message(
                        subject="Irregular Cycle Alert",
                        recipients=[user.email],
                        body=f"Hi {user.username},\n\nYour last cycle length was {last_length} days, which is irregular compared to your average of {avg_cycle} days. Please consult your healthcare provider if needed.\n\n- HerSync Team"
                    )
                    mail.send(msg)
                    return jsonify({"sent": 1, "msg": "Email and notification sent."}), 200
            except Exception as e:
                print(f"Failed to send irregular cycle email: {e}")
                return jsonify({"sent": 0, "msg": "Failed to send email, notification created."}), 500
        else:
            return jsonify({"sent": 0, "msg": "No irregularity detected."}), 200
 
 
# Utility: Send notifications and emails for due reminders (to be called by a scheduler)
@reminder_bp.route('/send_due_reminders', methods=['POST'])
def send_due_reminders():
    from datetime import datetime, date
    from models import Notification, User
    now = datetime.now().time()
    today = date.today()
    reminders = MedicationReminder.query.filter_by(start_date=today).all()
    sent_count = 0
    for reminder in reminders:
        # Only send if the time matches (within a 5-minute window)
        if abs((datetime.combine(today, reminder.time) - datetime.now()).total_seconds()) < 300:
            user = User.query.get(reminder.user_id)
            if not user or not user.email:
                continue
            # Check if notification already exists for this reminder and today
            exists = Notification.query.filter_by(user_id=user.id, message=reminder.name, scheduled_for=datetime.combine(today, reminder.time)).first()
            if exists:
                continue
            notif_msg = f"Medication Reminder: {reminder.name} at {reminder.time.strftime('%H:%M')}"
            notification = Notification(
                user_id=user.id,
                message=notif_msg,
                type='reminder',
                scheduled_for=datetime.combine(today, reminder.time)
            )
            db.session.add(notification)
            db.session.commit()
            try:
                mail = current_app.extensions.get('mail')
                if mail:
                    msg = Message(
                        subject="Medication Reminder",
                        recipients=[user.email],
                        body=f"Hi {user.username},\n\nThis is your scheduled medication reminder: {reminder.name} at {reminder.time.strftime('%H:%M')}.\n\n- HerSync Team"
                    )
                    mail.send(msg)
            except Exception as e:
                print(f"Failed to send scheduled reminder email: {e}")
            sent_count += 1
    return jsonify({"sent": sent_count}), 200
 
# DELETE: Remove a medication reminder
@reminder_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_reminder(id):
    user_id = get_jwt_identity()
    rem = MedicationReminder.query.filter_by(id=id, user_id=user_id).first_or_404()
    # Delete all notifications for this reminder (by matching name and user)
    from models import Notification
    Notification.query.filter_by(user_id=user_id, message=f"Medication Reminder: {rem.name} at {rem.time.strftime('%H:%M')}").delete()
    db.session.delete(rem)
    db.session.commit()
    return '', 204