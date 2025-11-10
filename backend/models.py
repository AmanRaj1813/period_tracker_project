from extensions import db

class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    feedback = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.now())
from werkzeug.security import generate_password_hash, check_password_hash
 
 
class User(db.Model):
    """
    User model stores user account information, authentication, and profile data.
    Normalized: Each user has unique username and email. Related to CycleLog, SymptomLog, MedicationReminder, HealthInsight, Notification via user_id.
    """
    id = db.Column(db.Integer, primary_key=True)  # Unique user ID
    username = db.Column(db.String(150), unique=True, nullable=False)  # Username
    email = db.Column(db.String(150), unique=True, nullable=False)  # Email address
    password_hash = db.Column(db.String(256), nullable=False)  # Hashed password
    date_of_birth = db.Column(db.Date, nullable=True)  # Optional DOB
    cycle_length_avg = db.Column(db.Integer, default=28)  # Average cycle length
    preferences = db.Column(db.JSON, default={})  # User preferences (JSON)
    profile_photo = db.Column(db.String(255), nullable=True)  # Profile photo URL
    reset_token = db.Column(db.String(128), nullable=True)  # Password reset token
    reset_token_expiry = db.Column(db.DateTime, nullable=True)  # Token expiry
 
    def set_password(self, password):
        """Set hashed password for user."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Check if password matches hash."""
        return check_password_hash(self.password_hash, password)
 
class CycleLog(db.Model):
    """
    CycleLog model records menstrual cycle events for each user.
    Normalized: Each log references a user by user_id foreign key.
    """
    id = db.Column(db.Integer, primary_key=True)  # Unique log ID
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # Reference to User
    start_date = db.Column(db.Date, nullable=False)  # Cycle start date
    end_date = db.Column(db.Date, nullable=True)  # Cycle end date
    flow_intensity = db.Column(db.String(20), nullable=False)  # Flow intensity
    notes = db.Column(db.Text, default='')  # Optional notes
    created_at = db.Column(db.DateTime, default=db.func.now())  # Log creation timestamp
 
class SymptomLog(db.Model):
    """
    SymptomLog model records symptoms for each user and cycle.
    Normalized: Each log references a user by user_id foreign key.
    """
    id = db.Column(db.Integer, primary_key=True)  # Unique symptom log ID
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # Reference to User
    date = db.Column(db.Date, nullable=False)  # Date of symptom
    category = db.Column(db.String(50), nullable=True)  # Symptom category
    symptom_type = db.Column(db.String(100), nullable=False)  # Symptom type
    severity = db.Column(db.Integer, default=1)  # Severity (1-5)
    notes = db.Column(db.Text, default='')  # Optional notes
    created_at = db.Column(db.DateTime, default=db.func.now())  # Log creation timestamp
 
class MedicationReminder(db.Model):
    """
    MedicationReminder model stores reminders for medications.
    Normalized: Each reminder references a user by user_id foreign key.
    """
    id = db.Column(db.Integer, primary_key=True)  # Unique reminder ID
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # Reference to User
    name = db.Column(db.String(200), nullable=False)  # Medication name
    dosage = db.Column(db.String(100), default='')  # Dosage info
    time = db.Column(db.Time, nullable=False)  # Reminder time
    frequency = db.Column(db.String(20), nullable=False)  # Frequency
    start_date = db.Column(db.Date, nullable=False)  # Start date
    end_date = db.Column(db.Date, nullable=True)  # End date
    category = db.Column(db.String(50), default='Menstrual')  # Category
    tags = db.Column(db.JSON, default=[])  # Tags (JSON)
    created_at = db.Column(db.DateTime, default=db.func.now())  # Reminder creation timestamp
 
class HealthInsight(db.Model):
    """
    HealthInsight model stores generated health insights for users.
    Normalized: Each insight references a user by user_id foreign key.
    """
    id = db.Column(db.Integer, primary_key=True)  # Unique insight ID
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # Reference to User
    generated_on = db.Column(db.DateTime, default=db.func.now())  # Insight generation timestamp
    summary = db.Column(db.Text, default='')  # Summary text
    predicted_ovulation = db.Column(db.Date, nullable=True)  # Predicted ovulation date
    next_cycle_start = db.Column(db.Date, nullable=True)  # Next cycle start date
    meta = db.Column(db.JSON, default={})  # Additional metadata (JSON)
 
class Notification(db.Model):
    """
    Notification model stores notifications for users.
    Normalized: Each notification references a user by user_id foreign key.
    """
    id = db.Column(db.Integer, primary_key=True)  # Unique notification ID
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # Reference to User
    message = db.Column(db.String(255), nullable=False)  # Notification message
    type = db.Column(db.String(50), default='general')  # Notification type
    scheduled_for = db.Column(db.DateTime, nullable=True)  # Scheduled time
    sent_at = db.Column(db.DateTime, nullable=True)  # Sent timestamp
    is_read = db.Column(db.Boolean, default=False)  # Read status
    created_at = db.Column(db.DateTime, default=db.func.now())  # Notification creation timestamp