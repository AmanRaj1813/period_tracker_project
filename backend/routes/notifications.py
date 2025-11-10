from flask import Blueprint, jsonify
from models import Notification
from schemas import NotificationSchema
from flask_jwt_extended import jwt_required, get_jwt_identity
 
# Define the Blueprint with a clear name
notifications_bp = Blueprint('notifications', __name__, url_prefix='/api/notifications')
 
# Initialize schema
many_schema = NotificationSchema(many=True)
 
# GET: Return upcoming unread notifications for the user
@notifications_bp.route('/upcoming', methods=['GET'])
@jwt_required()
def upcoming_notifications():
    user_id = get_jwt_identity()
    # Return all unread notifications, regardless of scheduled_for date
    items = Notification.query.filter_by(user_id=user_id, is_read=False).order_by(Notification.scheduled_for.desc()).all()
    return jsonify(many_schema.dump(items)), 200


# GET: Return all notifications (read + unread)
@notifications_bp.route('/all', methods=['GET'])
@jwt_required()
def all_notifications():
    user_id = get_jwt_identity()
    items = Notification.query.filter_by(user_id=user_id).order_by(Notification.scheduled_for.desc()).all()
    return jsonify(many_schema.dump(items)), 200


# POST: mark a notification as read
@notifications_bp.route('/<int:notif_id>/read', methods=['POST'])
@jwt_required()
def mark_read(notif_id):
    try:
        user_id = get_jwt_identity()
        notif = Notification.query.filter_by(id=notif_id, user_id=user_id).first()
        if not notif:
            return jsonify({'msg': 'Notification not found'}), 404
        notif.is_read = True
        from extensions import db
        db.session.commit()
        return jsonify({'msg': 'Marked read'}), 200
    except Exception as e:
        return jsonify({'msg': 'Internal server error'}), 500


# POST: snooze a notification by minutes (simple implementation)
@notifications_bp.route('/<int:notif_id>/snooze', methods=['POST'])
@jwt_required()
def snooze_notification(notif_id):
    from flask import request
    try:
        data = request.get_json() or {}
        minutes = int(data.get('minutes', 0))
        user_id = get_jwt_identity()
        notif = Notification.query.filter_by(id=notif_id, user_id=user_id).first()
        if not notif:
            return jsonify({'msg': 'Notification not found'}), 404

        from datetime import timedelta
        if notif.scheduled_for is None:
            return jsonify({'msg': 'Cannot snooze this notification'}), 400

        notif.scheduled_for = notif.scheduled_for + timedelta(minutes=minutes)
        from extensions import db
        db.session.commit()
        return jsonify({'msg': 'Snoozed', 'scheduled_for': notif.scheduled_for.isoformat()}), 200
    except Exception as e:
        return jsonify({'msg': 'Internal server error'}), 500