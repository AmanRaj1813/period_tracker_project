
from marshmallow import Schema, fields
 
class CycleLogSchema(Schema):
    id = fields.Int(dump_only=True)
    start_date = fields.Date(required=True)
    end_date = fields.Date(allow_none=True)
    flow_intensity = fields.Str(required=True)
    notes = fields.Str()
    created_at = fields.DateTime()
 
class SymptomLogSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    category = fields.Str()
    symptom_type = fields.Str(required=True)
    severity = fields.Int(required=True)
    notes = fields.Str()
    created_at = fields.DateTime()
 
class MedicationReminderSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    dosage = fields.Str()
    time = fields.Time(required=True)
    frequency = fields.Str(required=True)
    start_date = fields.Date(required=True)
    end_date = fields.Date(allow_none=True)
    category = fields.Str()
    tags = fields.List(fields.Str())
    created_at = fields.DateTime()
 
class HealthInsightSummarySchema(Schema):
    id = fields.Int(dump_only=True)
    next_cycle_start = fields.Date()
    summary = fields.Str()
    meta = fields.Dict()
 
class HealthInsightPredictionSchema(Schema):
    id = fields.Int(dump_only=True)
    predicted_ovulation = fields.Date()
    next_cycle_start = fields.Date()
    meta = fields.Dict()
 
class NotificationSchema(Schema):
    id = fields.Int(dump_only=True)
    message = fields.Str()
    type = fields.Str()
    scheduled_for = fields.DateTime()
    sent_at = fields.DateTime()
    is_read = fields.Bool()
    created_at = fields.DateTime()

class FeedbackSchema(Schema):
    id = fields.Int(dump_only=True)
    user_id = fields.Int(allow_none=True)
    feedback = fields.Str(required=True)
    created_at = fields.DateTime()