from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from db_utils import DatabaseManager  # type: ignore # Fixed typo here
import os
import hashlib
import secrets
import re
from datetime import datetime, timedelta
import mimetypes

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Initialize database
db = DatabaseManager()

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = request.form.get('remember') == 'on'
        
        if not email or not password:
            flash('Email and password are required.', 'error')
            return render_template('login.html')
        
        user = db.get_user_by_email(email)
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['user_email'] = user['email']
            session['user_name'] = user['first_name']
            
            # Set session timeout based on remember me
            if remember:
                session.permanent = True
                app.permanent_session_lifetime = timedelta(days=30)
            else:
                app.permanent_session_lifetime = timedelta(hours=2)
            
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('login.html')

@app.route('/signup')
def signup():
    """Registration page - GET request"""
    return render_template('signup.html')

@app.route('/register', methods=['POST'])
def register():
    """Handle registration form submission"""
    first_name = request.form.get('firstName')
    last_name = request.form.get('lastName')
    email = request.form.get('email')
    phone = request.form.get('phone')
    country = request.form.get('country')
    password = request.form.get('password')
    confirm_password = request.form.get('confirmPassword')
    terms = request.form.get('terms') == 'on'
    
    # Validation
    errors = []
    
    if not all([first_name, last_name, email, phone, country, password, confirm_password]):
        errors.append('All fields are required.')
    
    if not terms:
        errors.append('You must accept the terms and conditions.')
    
    if password != confirm_password:
        errors.append('Passwords do not match.')
    
    if len(password) < 8:
        errors.append('Password must be at least 8 characters long.')
    
    # Email validation
    email_pattern = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    if not re.match(email_pattern, email):
        errors.append('Please enter a valid email address.')
    
    # Check if user already exists
    if db.get_user_by_email(email):
        errors.append('An account with this email already exists.')
    
    if errors:
        for error in errors:
            flash(error, 'error')
        return render_template('signup.html')
    
    # Create user
    password_hash = generate_password_hash(password)
    user_id = db.create_user(
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone=phone,
        country=country,
        password_hash=password_hash
    )
    
    if user_id:
        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))
    else:
        flash('An error occurred while creating your account.', 'error')
        return render_template('signup.html')

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Forgot password page"""
    if request.method == 'POST':
        email = request.form.get('email')
        
        if not email:
            flash('Email is required.', 'error')
            return render_template('forget_password.html')
        
        user = db.get_user_by_email(email)
        if user:
            # Generate reset token
            reset_token = secrets.token_urlsafe(32)
            db.create_password_reset_token(user['id'], reset_token)
            
            # In production, send email with reset link
            flash('If an account with that email exists, we\'ve sent password reset instructions.', 'success')
        else:
            # Don't reveal if email exists
            flash('If an account with that email exists, we\'ve sent password reset instructions.', 'success')
    
    return render_template('forget_password.html')

@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    """Reset password page"""
    token = request.args.get('token')
    
    if not token:
        flash('Invalid or missing reset token.', 'error')
        return redirect(url_for('forgot_password'))
    
    if request.method == 'POST':
        new_password = request.form.get('newPassword')
        confirm_password = request.form.get('confirmPassword')
        
        if not new_password or not confirm_password:
            flash('Both password fields are required.', 'error')
            return render_template('reset_password.html')
        
        if new_password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('reset_password.html')
        
        if len(new_password) < 8:
            flash('Password must be at least 8 characters long.', 'error')
            return render_template('reset_password.html')
        
        # Verify token and reset password
        if db.reset_password_with_token(token, generate_password_hash(new_password)):
            flash('Password reset successfully! Please log in with your new password.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Invalid or expired reset token.', 'error')
            return redirect(url_for('forgot_password'))
    
    return render_template('reset_password.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    """User dashboard"""
    if 'user_id' not in session:
        flash('Please log in to access your dashboard.', 'error')
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    stats = {
        'files_analyzed': db.get_user_analysis_count(user_id),
        'quizzes_taken': db.get_user_quiz_count(user_id),
        'incidents_reported': db.get_user_incident_count(user_id),
        'security_score': db.get_user_security_score(user_id)
    }
    
    recent_activities = db.get_user_recent_activities(user_id, limit=5)
    
    return render_template('dashboard.html', stats=stats, activities=recent_activities)

@app.route('/malware')
def malware_analysis():
    """Malware analysis tool"""
    return render_template('malware.html')

@app.route('/password-checker')
def password_analysis():
    """Password analysis tool"""
    return render_template('password_checker.html')

@app.route('/quiz')
def security_quizzes():
    """Security quizzes"""
    return render_template('quiz.html')

@app.route('/report', methods=['GET', 'POST'])
def report_incident():
    """Report security incident"""
    if request.method == 'POST':
        # Extract form data
        incident_data = {
            'reporter_name': request.form.get('reporterName'),
            'reporter_email': request.form.get('reporterEmail'),
            'reporter_phone': request.form.get('reporterPhone'),
            'reporter_organization': request.form.get('reporterOrganization'),
            'incident_type': request.form.get('incidentType'),
            'priority': request.form.get('priority'),
            'incident_date': request.form.get('incidentDate'),
            'incident_time': request.form.get('incidentTime'),
            'incident_title': request.form.get('incidentTitle'),
            'incident_description': request.form.get('incidentDescription'),
            'affected_systems': request.form.get('affectedSystems'),
            'operating_system': request.form.get('operatingSystem'),
            'ip_address': request.form.get('ipAddress'),
            'browser_used': request.form.get('browserUsed'),
            'user_id': session.get('user_id')
        }
        
        # Validate required fields
        required_fields = ['reporter_name', 'reporter_email', 'incident_type', 
                          'priority', 'incident_date', 'incident_title', 'incident_description']
        
        missing_fields = [field for field in required_fields if not incident_data.get(field)]
        
        if missing_fields:
            flash('Please fill in all required fields.', 'error')
            return render_template('report.html')
        
        # Create incident report
        incident_id = db.create_incident_report(**incident_data)
        
        if incident_id:
            flash(f'Incident report submitted successfully. Reference ID: INC-{str(incident_id).zfill(6)}', 'success')
            return redirect(url_for('dashboard') if 'user_id' in session else url_for('index'))
        else:
            flash('An error occurred while submitting the report.', 'error')
    
    return render_template('report.html')

# API Routes
@app.route('/api/analyze-file', methods=['POST'])
def analyze_file():
    """API endpoint for file analysis"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Calculate file hashes
        md5_hash = hashlib.md5()
        sha1_hash = hashlib.sha1()
        sha256_hash = hashlib.sha256()
        
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                md5_hash.update(chunk)
                sha1_hash.update(chunk)
                sha256_hash.update(chunk)
        
        file_size = os.path.getsize(filepath)
        file_type = mimetypes.guess_type(filename)[0] or 'unknown'
        
        # Simulate malware analysis (in production, integrate with actual AV engines)
        analysis_result = {
            'filename': filename,
            'file_size': file_size,
            'file_type': file_type,
            'md5': md5_hash.hexdigest(),
            'sha1': sha1_hash.hexdigest(),
            'sha256': sha256_hash.hexdigest(),
            'threat_detected': False,  # Simulate clean file
            'scan_engines': 0,
            'detections': 0,
            'risk_level': 'low',
            'analysis_date': datetime.now().isoformat()
        }
        
        # Store analysis in database
        if 'user_id' in session:
            db.store_file_analysis(session['user_id'], analysis_result)
        
        # Clean up uploaded file
        os.remove(filepath)
        
        return jsonify(analysis_result)

@app.route('/api/analyze-password', methods=['POST'])
def analyze_password():
    """API endpoint for password analysis"""
    data = request.get_json()
    password = data.get('password', '')
    
    if not password:
        return jsonify({'error': 'No password provided'}), 400
    
    # Password strength analysis
    score = 0
    feedback = []
    
    # Length check
    if len(password) >= 8:
        score += 20
    else:
        feedback.append('Use at least 8 characters')
    
    if len(password) >= 12:
        score += 10
    
    # Character variety checks
    if re.search(r'[a-z]', password):
        score += 15
    else:
        feedback.append('Include lowercase letters')
    
    if re.search(r'[A-Z]', password):
        score += 15
    else:
        feedback.append('Include uppercase letters')
    
    if re.search(r'\d', password):
        score += 15
    else:
        feedback.append('Include numbers')
    
    if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        score += 15
    else:
        feedback.append('Include special characters')
    
    # Bonus checks
    if len(password) >= 16:
        score += 10
    
    # Determine strength level
    if score >= 80:
        strength = 'Very Strong'
        level = 5
    elif score >= 70:
        strength = 'Strong'
        level = 4
    elif score >= 50:
        strength = 'Good'
        level = 3
    elif score >= 30:
        strength = 'Weak'
        level = 2
    else:
        strength = 'Very Weak'
        level = 1
    
    result = {
        'score': score,
        'strength': strength,
        'level': level,
        'feedback': feedback,
        'length': len(password),
        'has_uppercase': bool(re.search(r'[A-Z]', password)),
        'has_lowercase': bool(re.search(r'[a-z]', password)),
        'has_numbers': bool(re.search(r'\d', password)),
        'has_symbols': bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))
    }
    
    return jsonify(result)

@app.route('/api/quiz/<quiz_type>')
def get_quiz(quiz_type):
    """Get quiz questions by type"""
    questions = db.get_quiz_questions(quiz_type)
    return jsonify(questions)

@app.route('/api/submit-quiz', methods=['POST'])
def submit_quiz():
    """Submit quiz results"""
    data = request.get_json()
    quiz_type = data.get('quiz_type')
    answers = data.get('answers')
    
    if not quiz_type or not answers:
        return jsonify({'error': 'Missing quiz data'}), 400
    
    # Calculate score
    questions = db.get_quiz_questions(quiz_type)
    correct_answers = 0
    total_questions = len(questions)
    
    for i, question in enumerate(questions):
        user_answer = answers.get(str(i))
        if user_answer == question['correct_answer']:
            correct_answers += 1
    
    score = (correct_answers / total_questions) * 100 if total_questions > 0 else 0
    
    # Store quiz result
    if 'user_id' in session:
        db.store_quiz_result(session['user_id'], quiz_type, score, answers)
    
    result = {
        'score': score,
        'correct_answers': correct_answers,
        'total_questions': total_questions,
        'passed': score >= 70
    }
    
    return jsonify(result)

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(debug=True)