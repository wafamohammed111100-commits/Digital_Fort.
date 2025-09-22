import sqlite3
import os
from datetime import datetime, timedelta
import json
from typing import Optional, Dict, List, Any

class DatabaseManager:
    def __init__(self, db_path: str = 'digital_fort.db'):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection with row factory"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database with all required tables"""
        if not os.path.exists(self.db_path):
            from init_database import create_tables
            create_tables(self.db_path)
    
    # User Management
    def create_user(self, first_name: str, last_name: str, email: str, 
                   phone: str, country: str, password_hash: str) -> Optional[int]:
        """Create a new user"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO users (first_name, last_name, email, phone, country, password_hash)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (first_name, last_name, email, phone, country, password_hash))
                return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def update_user_last_login(self, user_id: int):
        """Update user's last login time"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users SET last_login = ? WHERE id = ?
            """, (datetime.now(), user_id))
    
    # Password Reset
    def create_password_reset_token(self, user_id: int, token: str) -> bool:
        """Create password reset token"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                expires_at = datetime.now() + timedelta(hours=1)
                cursor.execute("""
                    INSERT INTO password_reset_tokens (user_id, token, expires_at)
                    VALUES (?, ?, ?)
                """, (user_id, token, expires_at))
                return True
        except:
            return False
    
    def reset_password_with_token(self, token: str, new_password_hash: str) -> bool:
        """Reset password using token"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Verify token is valid and not expired
                cursor.execute("""
                    SELECT user_id FROM password_reset_tokens 
                    WHERE token = ? AND expires_at > ? AND used = 0
                """, (token, datetime.now()))
                
                row = cursor.fetchone()
                if not row:
                    return False
                
                user_id = row['user_id']
                
                # Update password
                cursor.execute("""
                    UPDATE users SET password_hash = ? WHERE id = ?
                """, (new_password_hash, user_id))
                
                # Mark token as used
                cursor.execute("""
                    UPDATE password_reset_tokens SET used = 1 WHERE token = ?
                """, (token,))
                
                return True
        except:
            return False
    
    # File Analysis
    def store_file_analysis(self, user_id: int, analysis_data: Dict) -> Optional[int]:
        """Store file analysis results"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO file_analyses (user_id, filename, file_size, file_type,
                                             md5_hash, sha1_hash, sha256_hash, 
                                             threat_detected, scan_engines, detections,
                                             risk_level, analysis_results)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    user_id,
                    analysis_data['filename'],
                    analysis_data['file_size'],
                    analysis_data['file_type'],
                    analysis_data['md5'],
                    analysis_data['sha1'],
                    analysis_data['sha256'],
                    analysis_data['threat_detected'],
                    analysis_data['scan_engines'],
                    analysis_data['detections'],
                    analysis_data['risk_level'],
                    json.dumps(analysis_data)
                ))
                return cursor.lastrowid
        except:
            return None
    
    def get_user_analysis_count(self, user_id: int) -> int:
        """Get count of analyses performed by user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) as count FROM file_analyses WHERE user_id = ?
            """, (user_id,))
            return cursor.fetchone()['count']
    
    def get_user_file_analyses(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Get user's file analyses"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM file_analyses 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (user_id, limit))
            return [dict(row) for row in cursor.fetchall()]
    
    # Quiz Management
    def get_quiz_questions(self, quiz_type: str) -> List[Dict]:
        """Get quiz questions by type"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM quiz_questions 
                WHERE quiz_type = ? 
                ORDER BY question_order
            """, (quiz_type,))
            return [dict(row) for row in cursor.fetchall()]
    
    def store_quiz_result(self, user_id: int, quiz_type: str, score: float, answers: Dict) -> Optional[int]:
        """Store quiz results"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO quiz_results (user_id, quiz_type, score, answers, passed)
                    VALUES (?, ?, ?, ?, ?)
                """, (user_id, quiz_type, score, json.dumps(answers), score >= 70))
                return cursor.lastrowid
        except:
            return None
    
    def get_user_quiz_count(self, user_id: int) -> int:
        """Get count of quizzes taken by user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) as count FROM quiz_results WHERE user_id = ?
            """, (user_id,))
            return cursor.fetchone()['count']
    
    def get_user_quiz_results(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Get user's quiz results"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM quiz_results 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (user_id, limit))
            return [dict(row) for row in cursor.fetchall()]
    
    # Incident Reports
    def create_incident_report(self, **kwargs) -> Optional[int]:
        """Create incident report"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO incident_reports (
                        user_id, reporter_name, reporter_email, reporter_phone,
                        reporter_organization, incident_type, priority, incident_date,
                        incident_time, incident_title, incident_description,
                        affected_systems, operating_system, ip_address, browser_used
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    kwargs.get('user_id'),
                    kwargs.get('reporter_name'),
                    kwargs.get('reporter_email'),
                    kwargs.get('reporter_phone'),
                    kwargs.get('reporter_organization'),
                    kwargs.get('incident_type'),
                    kwargs.get('priority'),
                    kwargs.get('incident_date'),
                    kwargs.get('incident_time'),
                    kwargs.get('incident_title'),
                    kwargs.get('incident_description'),
                    kwargs.get('affected_systems'),
                    kwargs.get('operating_system'),
                    kwargs.get('ip_address'),
                    kwargs.get('browser_used')
                ))
                return cursor.lastrowid
        except:
            return None
    
    def get_user_incident_count(self, user_id: int) -> int:
        """Get count of incidents reported by user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) as count FROM incident_reports WHERE user_id = ?
            """, (user_id,))
            return cursor.fetchone()['count']
    
    def get_user_incidents(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Get user's incident reports"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM incident_reports 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (user_id, limit))
            return [dict(row) for row in cursor.fetchall()]
    
    # User Statistics
    def get_user_security_score(self, user_id: int) -> int:
        """Calculate user's security awareness score"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Base score
            score = 50
            
            # Quiz performance (max +30 points)
            cursor.execute("""
                SELECT AVG(score) as avg_score FROM quiz_results 
                WHERE user_id = ? AND created_at > ?
            """, (user_id, datetime.now() - timedelta(days=30)))
            
            result = cursor.fetchone()
            if result['avg_score']:
                score += min(30, int(result['avg_score'] * 0.3))
            
            # Activity level (max +20 points)
            cursor.execute("""
                SELECT COUNT(*) as activity_count FROM (
                    SELECT created_at FROM file_analyses WHERE user_id = ?
                    UNION ALL
                    SELECT created_at FROM quiz_results WHERE user_id = ?
                    UNION ALL
                    SELECT created_at FROM incident_reports WHERE user_id = ?
                ) WHERE created_at > ?
            """, (user_id, user_id, user_id, datetime.now() - timedelta(days=30)))
            
            activity_count = cursor.fetchone()['activity_count']
            score += min(20, activity_count * 2)
            
            return min(100, max(0, score))
    
    def get_user_recent_activities(self, user_id: int, limit: int = 5) -> List[Dict]:
        """Get user's recent activities"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            activities = []
            
            # Recent file analyses
            cursor.execute("""
                SELECT 'file_analysis' as type, filename as title, created_at 
                FROM file_analyses 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (user_id, limit))
            activities.extend([dict(row) for row in cursor.fetchall()])
            
            # Recent quiz results
            cursor.execute("""
                SELECT 'quiz' as type, 
                       CASE quiz_type
                           WHEN 'phishing' THEN 'Phishing Quiz'
                           WHEN 'passwords' THEN 'Password Security Quiz'
                           WHEN 'malware' THEN 'Malware Quiz'
                           ELSE quiz_type
                       END as title,
                       created_at
                FROM quiz_results 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (user_id, limit))
            activities.extend([dict(row) for row in cursor.fetchall()])
            
            # Recent incident reports
            cursor.execute("""
                SELECT 'incident' as type, incident_title as title, created_at
                FROM incident_reports 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (user_id, limit))
            activities.extend([dict(row) for row in cursor.fetchall()])
            
            # Sort by date and limit
            activities.sort(key=lambda x: x['created_at'], reverse=True)
            return activities[:limit]
    
    # Admin functions
    def get_all_users(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """Get all users (admin function)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, first_name, last_name, email, country, 
                       created_at, last_login, is_active
                FROM users 
                ORDER BY created_at DESC 
                LIMIT ? OFFSET ?
            """, (limit, offset))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_platform_statistics(self) -> Dict:
        """Get platform-wide statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            stats = {}
            
            # Total users
            cursor.execute("SELECT COUNT(*) as count FROM users")
            stats['total_users'] = cursor.fetchone()['count']
            
            # Active users (logged in within last 30 days)
            cursor.execute("""
                SELECT COUNT(*) as count FROM users 
                WHERE last_login > ?
            """, (datetime.now() - timedelta(days=30),))
            stats['active_users'] = cursor.fetchone()['count']
            
            # Total file analyses
            cursor.execute("SELECT COUNT(*) as count FROM file_analyses")
            stats['total_analyses'] = cursor.fetchone()['count']
            
            # Total quiz attempts
            cursor.execute("SELECT COUNT(*) as count FROM quiz_results")
            stats['total_quiz_attempts'] = cursor.fetchone()['count']
            
            # Total incidents reported
            cursor.execute("SELECT COUNT(*) as count FROM incident_reports")
            stats['total_incidents'] = cursor.fetchone()['count']
            
            # Threats detected
            cursor.execute("""
                SELECT COUNT(*) as count FROM file_analyses 
                WHERE threat_detected = 1
            """, )
            stats['threats_detected'] = cursor.fetchone()['count']
            
            return stats
    
    def cleanup_expired_tokens(self):
        """Clean up expired password reset tokens"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM password_reset_tokens 
                WHERE expires_at < ? OR used = 1
            """, (datetime.now(),))
    
    def backup_database(self, backup_path: str) -> bool:
        """Create database backup"""
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            return True
        except Exception as e:
            print(f"Backup failed: {e}")
            return False