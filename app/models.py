from datetime import datetime, timezone
from . import db
class Transaction(db.Model):
    id = db.Column(db.String(60), primary_key=True)
    date = db.Column(db.Date, nullable=False, index=True)
    customer = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    product = db.Column(db.String(180), nullable=False)
    sales = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    profit = db.Column(db.Float, nullable=False)
class PipelineRun(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    rows_read = db.Column(db.Integer, default=0)
    rows_loaded = db.Column(db.Integer, default=0)
    rows_rejected = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), nullable=False)
    message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
