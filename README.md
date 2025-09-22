# Digital Fort - Security Awareness Platform

A comprehensive cybersecurity awareness platform providing advanced analysis tools, educational resources, and interactive testing to enhance security knowledge and skills.

## Features

### 🔒 Security Analysis Tools
- **Malware Analysis**: Upload and analyze files for potential threats
- **Password Analysis**: Evaluate password strength and get improvement recommendations
- **Security Quizzes**: Interactive tests on various cybersecurity topics

### 👤 User Management
- User registration and authentication
- Password reset functionality
- User dashboard with activity tracking
- Security scoring system

### 📊 Incident Reporting
- Comprehensive incident reporting system
- Multiple incident types and priority levels
- File attachment support for evidence

### 📚 Educational Content
- Phishing awareness training
- Password security best practices
- Multiple quiz categories covering key security topics

## Installation

### Prerequisites
- Python 3.8 or higher
- SQLite3 (included with Python)

### Quick Setup

1. **Clone the repository**
```bash
git clone https://github.com/your-repo/digital-fort.git
cd digital-fort
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Initialize the database**
```bash
python init_database.py
```

4. **Set environment variables**
```bash
export SECRET_KEY="your-secret-key-here"
export FLASK_ENV="development"  # for development
```

5. **Run the application**
```bash
python app.py
```

6. **Access the platform**
Open your browser and navigate to `http://localhost:5000`

### Production Installation

For production deployment:

```bash
pip install -e .
python setup.py
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key for sessions | None (required) |
| `FLASK_ENV` | Flask environment | `production` |
| `DATABASE_URL` | Database file path | `digital_fort.db` |
| `UPLOAD_FOLDER` | File upload directory | `uploads` |
| `MAX_CONTENT_LENGTH` | Max file upload size | `50MB` |

### Database Configuration

The application uses SQLite by default. The database is automatically created when you run `init_database.py`.

## Usage

### For Users

1. **Registration**: Create an account using the signup page
2. **Login**: Access your dashboard after authentication
3. **File Analysis**: Upload files to check for malware
4. **Password Testing**: Analyze password strength
5. **Take Quizzes**: Test your security knowledge
6. **Report Incidents**: Submit security incident reports

### For Administrators

Access admin features through the database or by creating an admin user:

```python
from db_utils import DatabaseManager
db = DatabaseManager()
# Set user as admin in database
```

## API Endpoints

### Authentication
- `POST /login` - User login
- `POST /signup` - User registration
- `GET /logout` - User logout

### Analysis Tools
- `POST /api/analyze-file` - File malware analysis
- `POST /api/analyze-password` - Password strength analysis

### Quizzes
- `GET /api/quiz/<type>` - Get quiz questions
- `POST /api/submit-quiz` - Submit quiz answers

## Database Schema

### Main Tables
- `users` - User accounts and profiles
- `file_analyses` - File analysis results
- `quiz_questions` - Quiz questions and answers
- `quiz_results` - User quiz attempts and scores
- `incident_reports` - Security incident reports
- `password_reset_tokens` - Password reset functionality

## Security Features

### Authentication
- Secure password hashing using bcrypt
- Session management with Flask-Session
- Password reset with secure tokens
- Configurable session timeouts

### File Handling
- Secure file upload with size limits
- File type validation
- Automatic cleanup of uploaded files
- Hash generation (MD5, SHA1, SHA256)

### Data Protection
- SQL injection prevention with parameterized queries
- XSS protection through template escaping
- CSRF protection (can be added with Flask-WTF)

## Development

### Project Structure
```
digital-fort/
├── app.py                 # Main Flask application
├── db_utils.py           # Database utilities
├── init_database.py      # Database initialization
├── setup.py              # Package setup
├── requirements.txt      # Python dependencies
├── templates/            # HTML templates (your existing files)
├── static/               # Static files (CSS, JS, images)
├── uploads/              # File upload directory
└── logs/                 # Application logs
```

### Adding New Features

1. **Database Changes**: Modify `init_database.py` and `db_utils.py`
2. **Routes**: Add new routes in `app.py`
3. **Templates**: Add HTML templates in the `templates/` directory
4. **Static Files**: Add CSS/JS files in the `static/` directory

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black .
flake8 .
```

## Deployment

### Production Deployment with Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . /app

RUN pip install -r requirements.txt
RUN python init_database.py

EXPOSE 5000
CMD ["python", "app.py"]
```

### Nginx Configuration

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location /static/ {
        alias /path/to/digital-fort/static/;
    }
}
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Email: support@digitalfort.com
- Documentation: https://docs.digitalfort.com
- Issues: https://github.com/your-repo/digital-fort/issues

## Changelog

### Version 1.0.0
- Initial release
- User authentication system
- File analysis tools
- Password strength checker
- Security quizzes
- Incident reporting system
- Responsive web interface

## Acknowledgments

- Flask framework for web application development
- SQLite for database management
- Bootstrap-inspired styling for responsive design
- Security community for best practices and guidelines