from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import uuid
import json
from datetime import datetime
from model.log_parser import LogParser
from model.anomaly_detector import AnomalyDetector
from model.models import db, User, LogFile, AnomalyResult

app = Flask(__name__)
app.secret_key = 'your_secret_key'
# Use absolute path for the database
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'logguard_users.db')}"
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# SQLAlchemy setup
with app.app_context():
    db.init_app(app)
    db.create_all()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Home route
@app.route('/')
def index():
    return render_template('index.html')

# Signup route
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        if User.query.filter_by(email=email).first():
            flash('Email already registered. Please log in.', 'warning')
            return redirect(url_for('login'))
        hashed_password = generate_password_hash(password)
        new_user = User(name=name, email=email, password_hash=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        flash('Signup successful! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('signup.html')

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Please try again.', 'danger')
    return render_template('login.html')

# Logout route
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

# Dashboard route
@app.route('/dashboard')
@login_required
def dashboard():
    log_files = LogFile.query.filter_by(user_id=current_user.id).order_by(LogFile.uploaded_at.desc()).all()
    anomaly_results = AnomalyResult.query.filter_by(user_id=current_user.id).order_by(AnomalyResult.created_at.desc()).all()
    return render_template('dashboard.html', log_files=log_files, anomaly_results=anomaly_results)

# Upload and analyze log file
@app.route('/upload_file', methods=['POST'])
@login_required
def upload_file():
    if 'file' not in request.files:
        flash('No file part in the request.', 'danger')
        return redirect(url_for('dashboard'))
    file = request.files['file']
    if file.filename == '':
        flash('No file selected.', 'danger')
        return redirect(url_for('dashboard'))
    filename = secure_filename(file.filename)
    unique_filename = f"{uuid.uuid4()}_{filename}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(filepath)
    file_size = os.path.getsize(filepath)
    # Save file info to DB
    log_file = LogFile(filename=filename, file_path=filepath, file_size=file_size, user_id=current_user.id)
    db.session.add(log_file)
    db.session.commit()
    # Parse and analyze
    parser = LogParser()
    parsed_logs = parser.parse_file(filepath)
    detector = AnomalyDetector()
    anomalies = detector.detect_anomalies(parsed_logs)
    total_logs = len(parsed_logs)
    anomaly_count = len(anomalies)
    anomaly_percentage = round((anomaly_count / total_logs) * 100, 2) if total_logs > 0 else 0.0

    # If ML model fails to detect any anomalies, retrain and re-run detection
    if anomaly_count == 0:
        from scripts.train_model import train_model
        train_model(filepath, model_output_dir="model")
        # Reload detector after retraining
        detector = AnomalyDetector()
        anomalies = detector.detect_anomalies(parsed_logs)
        anomaly_count = len(anomalies)
        anomaly_percentage = round((anomaly_count / total_logs) * 100, 2) if total_logs > 0 else 0.0
        flash('ML model was retrained on your uploaded log file due to no anomalies detected initially.', 'info')

    # Save result to DB
    result = AnomalyResult(
        log_file_id=log_file.id,
        user_id=current_user.id,
        total_logs=total_logs,
        anomaly_count=anomaly_count,
        anomaly_percentage=anomaly_percentage,
        results_data=json.dumps({'anomalies': anomalies, 'parsed_logs': parsed_logs})
    )
    db.session.add(result)
    db.session.commit()
    return redirect(url_for('view_results', result_id=result.id))

# View results
@app.route('/results/<int:result_id>')
@login_required
def view_results(result_id):
    result = AnomalyResult.query.get_or_404(result_id)
    if result.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('dashboard'))
    data = json.loads(result.results_data)
    anomalies = data.get('anomalies', [])

    # Group anomalies by template
    grouped = {}
    for anomaly in anomalies:
        template = anomaly.get('type', 'Unknown')
        if template not in grouped:
            grouped[template] = {**anomaly, 'count': 1, 'line_numbers': [anomaly['line_number']]}
        else:
            grouped[template]['count'] += 1
            grouped[template]['line_numbers'].append(anomaly['line_number'])
    grouped_anomalies = list(grouped.values())

    return render_template('results.html', result=result, anomalies=anomalies, grouped_anomalies=grouped_anomalies)

# API: Anomaly stats for dashboard
@app.route('/api/anomaly_stats')
@login_required
def anomaly_stats():
    results = AnomalyResult.query.filter_by(user_id=current_user.id).all()
    total_analyses = len(results)
    total_logs_analyzed = sum(r.total_logs for r in results)
    total_anomalies = sum(r.anomaly_count for r in results)
    avg_anomaly_rate = round((total_anomalies / total_logs_analyzed) * 100, 2) if total_logs_analyzed > 0 else 0.0
    return jsonify({
        'total_analyses': total_analyses,
        'total_logs_analyzed': total_logs_analyzed,
        'total_anomalies': total_anomalies,
        'avg_anomaly_rate': avg_anomaly_rate
    })

# API: Recent anomalies for dashboard
@app.route('/api/recent_anomalies')
@login_required
def recent_anomalies():
    results = AnomalyResult.query.filter_by(user_id=current_user.id).order_by(AnomalyResult.created_at.desc()).limit(10).all()
    data = []
    for r in results:
        data.append({
            'id': r.id,
            'filename': r.log_file.filename,
            'anomaly_count': r.anomaly_count,
            'anomaly_percentage': r.anomaly_percentage,
            'created_at': r.created_at.strftime('%Y-%m-%d %H:%M'),
        })
    return jsonify(data)

@app.route('/analyze/<int:file_id>')
@login_required
def analyze_file(file_id):
    log_file = LogFile.query.get_or_404(file_id)
    if log_file.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('dashboard'))
    # Parse and analyze
    parser = LogParser()
    parsed_logs = parser.parse_file(log_file.file_path)
    detector = AnomalyDetector()
    anomalies = detector.detect_anomalies(parsed_logs)
    total_logs = len(parsed_logs)
    anomaly_count = len(anomalies)
    anomaly_percentage = round((anomaly_count / total_logs) * 100, 2) if total_logs > 0 else 0.0
    # Save result to DB
    result = AnomalyResult(
        log_file_id=log_file.id,
        user_id=current_user.id,
        total_logs=total_logs,
        anomaly_count=anomaly_count,
        anomaly_percentage=anomaly_percentage,
        results_data=json.dumps({'anomalies': anomalies, 'parsed_logs': parsed_logs})
    )
    db.session.add(result)
    db.session.commit()
    return redirect(url_for('view_results', result_id=result.id))

if __name__ == '__main__':
    app.run(debug=True)
