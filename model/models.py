from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    log_files = db.relationship('LogFile', backref='user', lazy=True)
    anomaly_results = db.relationship('AnomalyResult', backref='user', lazy=True)

class LogFile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.Integer)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    anomaly_results = db.relationship('AnomalyResult', backref='log_file', lazy=True)

class AnomalyResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    log_file_id = db.Column(db.Integer, db.ForeignKey('log_file.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total_logs = db.Column(db.Integer, nullable=False)
    anomaly_count = db.Column(db.Integer, nullable=False)
    anomaly_percentage = db.Column(db.Float, nullable=False)
    results_data = db.Column(db.Text, nullable=False)  # JSON string of detailed results
    created_at = db.Column(db.DateTime, default=datetime.utcnow) 