import sqlite3
from datetime import datetime
import json

def create_tables(db_path: str):
    """Create all database tables and insert initial data"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Users table
        cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name VARCHAR(50) NOT NULL,
            last_name VARCHAR(50) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            phone VARCHAR(20),
            country VARCHAR(50),
            password_hash VARCHAR(255) NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            is_admin BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
        """)
        
        # Password reset tokens
        cursor.execute("""
        CREATE TABLE password_reset_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token VARCHAR(255) UNIQUE NOT NULL,
            expires_at TIMESTAMP NOT NULL,
            used BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
        """)
        
        # File analyses
        cursor.execute("""
        CREATE TABLE file_analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            filename VARCHAR(255) NOT NULL,
            file_size INTEGER NOT NULL,
            file_type VARCHAR(100),
            md5_hash VARCHAR(32),
            sha1_hash VARCHAR(40),
            sha256_hash VARCHAR(64),
            threat_detected BOOLEAN DEFAULT 0,
            scan_engines INTEGER DEFAULT 0,
            detections INTEGER DEFAULT 0,
            risk_level VARCHAR(20) DEFAULT 'low',
            analysis_results TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
        )
        """)
        
        # Quiz questions
        cursor.execute("""
        CREATE TABLE quiz_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_type VARCHAR(50) NOT NULL,
            question_order INTEGER NOT NULL,
            question_text TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_answer CHAR(1) NOT NULL,
            explanation TEXT,
            difficulty VARCHAR(20) DEFAULT 'medium',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        # Quiz results
        cursor.execute("""
        CREATE TABLE quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            quiz_type VARCHAR(50) NOT NULL,
            score REAL NOT NULL,
            answers TEXT,
            passed BOOLEAN DEFAULT 0,
            time_taken INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
        """)
        
        # Incident reports
        cursor.execute("""
        CREATE TABLE incident_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            reporter_name VARCHAR(100) NOT NULL,
            reporter_email VARCHAR(100) NOT NULL,
            reporter_phone VARCHAR(20),
            reporter_organization VARCHAR(100),
            incident_type VARCHAR(50) NOT NULL,
            priority VARCHAR(20) NOT NULL,
            incident_date DATE NOT NULL,
            incident_time TIME,
            incident_title VARCHAR(200) NOT NULL,
            incident_description TEXT NOT NULL,
            affected_systems VARCHAR(200),
            operating_system VARCHAR(50),
            ip_address VARCHAR(45),
            browser_used VARCHAR(50),
            status VARCHAR(20) DEFAULT 'open',
            assigned_to INTEGER,
            resolution TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL,
            FOREIGN KEY (assigned_to) REFERENCES users (id) ON DELETE SET NULL
        )
        """)
        
        # User activities log
        cursor.execute("""
        CREATE TABLE user_activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            activity_type VARCHAR(50) NOT NULL,
            activity_description TEXT,
            ip_address VARCHAR(45),
            user_agent TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
        """)
        
        # System settings
        cursor.execute("""
        CREATE TABLE system_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_key VARCHAR(100) UNIQUE NOT NULL,
            setting_value TEXT,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        # Create indexes for better performance
        cursor.execute("CREATE INDEX idx_users_email ON users (email)")
        cursor.execute("CREATE INDEX idx_password_reset_tokens_token ON password_reset_tokens (token)")
        cursor.execute("CREATE INDEX idx_password_reset_tokens_user_id ON password_reset_tokens (user_id)")
        cursor.execute("CREATE INDEX idx_file_analyses_user_id ON file_analyses (user_id)")
        cursor.execute("CREATE INDEX idx_quiz_results_user_id ON quiz_results (user_id)")
        cursor.execute("CREATE INDEX idx_incident_reports_user_id ON incident_reports (user_id)")
        cursor.execute("CREATE INDEX idx_user_activities_user_id ON user_activities (user_id)")
        
        # Insert initial quiz questions
        insert_quiz_questions(cursor)
        
        # Insert system settings
        insert_system_settings(cursor)
        
        conn.commit()
        print("Database initialized successfully!")
        
    except Exception as e:
        conn.rollback()
        print(f"Error creating database: {e}")
        raise
    finally:
        conn.close()

def insert_quiz_questions(cursor):
    """Insert sample quiz questions"""
    
    # Phishing Quiz Questions
    phishing_questions = [
        {
            "quiz_type": "phishing",
            "question_order": 1,
            "question_text": "Which of the following is a common sign of a phishing email?",
            "option_a": "Professional grammar and spelling",
            "option_b": "Urgent language demanding immediate action",
            "option_c": "Sender's email matches the organization domain",
            "option_d": "Personalized greeting with your full name",
            "correct_answer": "b",
            "explanation": "Phishing emails often use urgent language to pressure victims into acting quickly without thinking.",
            "difficulty": "easy"
        },
        {
            "quiz_type": "phishing",
            "question_order": 2,
            "question_text": "What should you do if you receive a suspicious email asking for your password?",
            "option_a": "Reply with your password immediately",
            "option_b": "Forward it to all your contacts",
            "option_c": "Delete it and report it to IT security",
            "option_d": "Click the link to verify it's legitimate",
            "correct_answer": "c",
            "explanation": "Never provide passwords via email. Delete suspicious emails and report them to security.",
            "difficulty": "easy"
        },
        {
            "quiz_type": "phishing",
            "question_order": 3,
            "question_text": "Which URL is most likely to be legitimate for a bank named 'SecureBank'?",
            "option_a": "secure-bank-login.com",
            "option_b": "securebank.com",
            "option_c": "secur3bank.net",
            "option_d": "secure_bank.org",
            "correct_answer": "b",
            "explanation": "Legitimate bank websites typically use their exact company name with common TLDs like .com",
            "difficulty": "medium"
        },
        {
            "quiz_type": "phishing",
            "question_order": 4,
            "question_text": "What is 'spear phishing'?",
            "option_a": "Phishing using fishing terminology",
            "option_b": "Targeted phishing aimed at specific individuals",
            "option_c": "Phishing through phone calls only",
            "option_d": "Automated mass phishing campaigns",
            "correct_answer": "b",
            "explanation": "Spear phishing targets specific individuals using personal information to make attacks more convincing.",
            "difficulty": "medium"
        },
        {
            "quiz_type": "phishing",
            "question_order": 5,
            "question_text": "Which email element should you always verify before clicking links?",
            "option_a": "The subject line",
            "option_b": "The sender's display name",
            "option_c": "The actual sender's email address",
            "option_d": "The email signature",
            "correct_answer": "c",
            "explanation": "Display names can be spoofed easily, but the actual email address is harder to fake convincingly.",
            "difficulty": "medium"
        },
        {
            "quiz_type": "phishing",
            "question_order": 6,
            "question_text": "What is the best way to verify a suspicious email from your bank?",
            "option_a": "Click the links in the email to check",
            "option_b": "Reply to the email asking for confirmation",
            "option_c": "Contact the bank directly using official contact information",
            "option_d": "Forward the email to friends for their opinion",
            "correct_answer": "c",
            "explanation": "Always contact organizations directly using official contact information, not information from suspicious emails.",
            "difficulty": "easy"
        },
        {
            "quiz_type": "phishing",
            "question_order": 7,
            "question_text": "What does 'CEO fraud' or 'whaling' typically involve?",
            "option_a": "Targeting marine biologists",
            "option_b": "Impersonating high-level executives",
            "option_c": "Attacking only small businesses",
            "option_d": "Using whale sounds in phone calls",
            "correct_answer": "b",
            "explanation": "Whaling attacks target high-value individuals by impersonating executives or other authority figures.",
            "difficulty": "medium"
        },
        {
            "quiz_type": "phishing",
            "question_order": 8,
            "question_text": "Which of these is NOT a common phishing delivery method?",
            "option_a": "Email",
            "option_b": "SMS/Text messages",
            "option_c": "Social media messages",
            "option_d": "Postal mail",
            "correct_answer": "d",
            "explanation": "While traditional mail can be used for scams, phishing typically refers to digital communication methods.",
            "difficulty": "easy"
        },
        {
            "quiz_type": "phishing",
            "question_order": 9,
            "question_text": "What should you look for in the URL bar to verify a secure website?",
            "option_a": "The website name in large text",
            "option_b": "HTTPS and a padlock icon",
            "option_c": "Colorful graphics and animations",
            "option_d": "Multiple popup windows",
            "correct_answer": "b",
            "explanation": "HTTPS and the padlock icon indicate encrypted connections, though they don't guarantee legitimacy.",
            "difficulty": "medium"
        },
        {
            "quiz_type": "phishing",
            "question_order": 10,
            "question_text": "What is 'pretexting' in the context of social engineering?",
            "option_a": "Writing text before sending emails",
            "option_b": "Creating a fabricated scenario to engage victims",
            "option_c": "Testing emails before sending them",
            "option_d": "Previewing websites before visiting them",
            "correct_answer": "b",
            "explanation": "Pretexting involves creating fake scenarios or identities to manipulate victims into divulging information.",
            "difficulty": "hard"
        }
    ]
    
    # Password Security Quiz Questions  
    password_questions = [
        {
            "quiz_type": "passwords",
            "question_order": 1,
            "question_text": "What is the minimum recommended length for a strong password?",
            "option_a": "6 characters",
            "option_b": "8 characters", 
            "option_c": "12 characters",
            "option_d": "16 characters",
            "correct_answer": "c",
            "explanation": "Most security experts recommend at least 12 characters for strong passwords, with longer being better.",
            "difficulty": "easy"
        },
        {
            "quiz_type": "passwords",
            "question_order": 2,
            "question_text": "Which of these passwords is strongest?",
            "option_a": "Password123!",
            "option_b": "P@ssw0rd!",
            "option_c": "MyDog'sName1sBuddy&HeIs7YearsOld",
            "option_d": "12345678",
            "correct_answer": "c",
            "explanation": "Long passphrases with mixed characters are stronger than short complex passwords or common patterns.",
            "difficulty": "medium"
        },
        {
            "quiz_type": "passwords",
            "question_order": 3,
            "question_text": "What is two-factor authentication (2FA)?",
            "option_a": "Using two different passwords",
            "option_b": "Logging in twice to the same account",
            "option_c": "Using two different methods to verify identity",
            "option_d": "Having two user accounts",
            "correct_answer": "c",
            "explanation": "2FA requires two different authentication methods, like a password plus a phone code.",
            "difficulty": "easy"
        },
        {
            "quiz_type": "passwords",
            "question_order": 4,
            "question_text": "How often should you change your passwords?",
            "option_a": "Every week",
            "option_b": "Every month", 
            "option_c": "Only when there's a security breach",
            "option_d": "Every 90 days regardless",
            "correct_answer": "c",
            "explanation": "Modern guidance suggests changing passwords only when compromised, as frequent changes can lead to weaker passwords.",
            "difficulty": "medium"
        },
        {
            "quiz_type": "passwords",
            "question_order": 5,
            "question_text": "What is the main benefit of using a password manager?",
            "option_a": "It makes passwords shorter",
            "option_b": "It allows you to use the same password everywhere",
            "option_c": "It generates and stores unique passwords for each account",
            "option_d": "It eliminates the need for passwords entirely",
            "correct_answer": "c",
            "explanation": "Password managers generate unique, strong passwords for each account and remember them for you.",
            "difficulty": "easy"
        },
        {
            "quiz_type": "passwords",
            "question_order": 6,
            "question_text": "Which is the most secure way to share a password with a colleague?",
            "option_a": "Send it in an email",
            "option_b": "Write it on a sticky note",
            "option_c": "Tell them verbally in person",
            "option_d": "Use a secure password sharing tool",
            "correct_answer": "d",
            "explanation": "Secure password sharing tools encrypt passwords and can control access and revocation.",
            "difficulty": "medium"
        },
        {
            "quiz_type": "passwords",
            "question_order": 7,
            "question_text": "What makes a 'passphrase' different from a traditional password?",
            "option_a": "It contains only letters",
            "option_b": "It's typically longer and uses full words",
            "option_c": "It doesn't need to be memorized",
            "option_d": "It changes automatically",
            "correct_answer": "b",
            "explanation": "Passphrases use multiple words to create length while remaining memorable, like 'Coffee!Morning$Sunshine#2024'",
            "difficulty": "medium"
        },
        {
            "quiz_type": "passwords",
            "question_order": 8,
            "question_text": "What should you do if you suspect your password has been compromised?",
            "option_a": "Wait a few days to see if anything happens",
            "option_b": "Change the password immediately",
            "option_c": "Make a small modification to the existing password",
            "option_d": "Contact the website to ask if it was compromised",
            "correct_answer": "b",
            "explanation": "Change compromised passwords immediately and check for any unauthorized activity on the account.",
            "difficulty": "easy"
        },
        {
            "quiz_type": "passwords",
            "question_order": 9,
            "question_text": "Which authentication factor is considered 'something you are'?",
            "option_a": "Password",
            "option_b": "Security token",
            "option_c": "Fingerprint",
            "option_d": "PIN code",
            "correct_answer": "c",
            "explanation": "Biometric factors like fingerprints, face recognition, or iris scans are 'something you are'.",
            "difficulty": "medium"
        },
        {
            "quiz_type": "passwords",
            "question_order": 10,
            "question_text": "What is 'credential stuffing'?",
            "option_a": "Creating very long passwords",
            "option_b": "Using leaked credentials to try logging into other sites",
            "option_c": "Storing multiple passwords in one place",
            "option_d": "Adding extra characters to existing passwords",
            "correct_answer": "b",
            "explanation": "Credential stuffing uses automated tools to try stolen username/password combinations across multiple sites.",
            "difficulty": "hard"
        }
    ]
    
    # Insert all questions
    all_questions = phishing_questions + password_questions
    
    for q in all_questions:
        cursor.execute("""
            INSERT INTO quiz_questions (quiz_type, question_order, question_text, 
                                      option_a, option_b, option_c, option_d,
                                      correct_answer, explanation, difficulty)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            q["quiz_type"], q["question_order"], q["question_text"],
            q["option_a"], q["option_b"], q["option_c"], q["option_d"],
            q["correct_answer"], q["explanation"], q["difficulty"]
        ))

def insert_system_settings(cursor):
    """Insert default system settings"""
    settings = [
        ("site_name", "Digital Fort", "Name of the security awareness platform"),
        ("max_file_size", "52428800", "Maximum file upload size in bytes (50MB)"),
        ("session_timeout", "7200", "Session timeout in seconds (2 hours)"),
        ("password_min_length", "8", "Minimum password length requirement"),
        ("enable_2fa", "1", "Enable two-factor authentication"),
        ("quiz_pass_score", "70", "Minimum score to pass quizzes (percentage)"),
        ("maintenance_mode", "0", "Enable maintenance mode (1=on, 0=off)"),
        ("email_notifications", "1", "Enable email notifications"),
        ("max_login_attempts", "5", "Maximum login attempts before lockout"),
        ("backup_retention_days", "30", "Number of days to retain backups")
    ]
    
    for key, value, description in settings:
        cursor.execute("""
            INSERT INTO system_settings (setting_key, setting_value, description)
            VALUES (?, ?, ?)
        """, (key, value, description))

if __name__ == "__main__":
    import sys
    db_path = sys.argv[1] if len(sys.argv) > 1 else "digital_fort.db"
    create_tables(db_path)