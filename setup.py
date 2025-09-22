"""
Digital Fort Security Awareness Platform
Setup and Installation Script
"""

from setuptools import setup, find_packages  # type: ignore # Fixed typo here
import os

# Read the README file for long description
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements from requirements.txt
def read_requirements():
    requirements = []
    if os.path.exists("requirements.txt"):
        with open("requirements.txt", "r", encoding="utf-8") as fh:
            requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]
    return requirements

setup(
    name="digital-fort",
    version="1.0.0",
    author="Digital Fort Team",
    author_email="admin@digitalfort.com",
    description="A comprehensive security awareness platform providing advanced analysis tools, educational resources, and interactive testing",
    long_description=read_readme() if os.path.exists("README.md") else "Digital Fort Security Awareness Platform",
    long_description_content_type="text/markdown",
    url="https://github.com/digitalfort/digital-fort",
    packages=find_packages(),
    include_package_data=True,
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Education",
        "Intended Audience :: Information Technology",
        "Topic :: Security",
        "Topic :: Education :: Computer Aided Instruction (CAI)",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Framework :: Flask",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "Flask>=2.3.0",
        "Flask-Session>=0.5.0",
        "Werkzeug>=2.3.0",
        "python-dateutil>=2.8.0",
        "bcrypt>=4.0.0",
        "cryptography>=41.0.0",
        "requests>=2.31.0",
        "Pillow>=10.0.0",
        "python-magic>=0.4.27",
        "email-validator>=2.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.7.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
            "pre-commit>=3.3.0",
        ],
        "production": [
            "gunicorn>=21.2.0",
            "gevent>=23.7.0",
            "supervisor>=4.2.0",
        ],
        "monitoring": [
            "prometheus-flask-exporter>=0.23.0",
            "sentry-sdk[flask]>=1.29.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "digital-fort=digital_fort.cli:main",
            "digital-fort-init=init_database:main",
        ],
    },
    package_data={
        "digital_fort": [
            "templates/*.html",
            "static/css/*.css",
            "static/js/*.js",
            "static/images/*",
            "config/*.ini",
        ],
    },
    data_files=[
        ("config", ["config/app.conf"]),
        ("systemd", ["systemd/digital-fort.service"]),
        ("nginx", ["nginx/digital-fort.conf"]),
    ],
    zip_safe=False,
    keywords="security cybersecurity awareness training education malware analysis password quiz",
    project_urls={
        "Bug Reports": "https://github.com/digitalfort/digital-fort/issues",
        "Documentation": "https://docs.digitalfort.com/",
        "Source": "https://github.com/digitalfort/digital-fort/",
        "Homepage": "https://digitalfort.com/",
    },
)

# Post-installation script
def post_install():
    """Post-installation setup tasks"""
    import subprocess
    import sys
    
    print("Setting up Digital Fort...")
    
    try:
        # Create required directories
        import os
        directories = [
            "uploads",
            "backups", 
            "logs",
            "temp",
            "static/uploads"
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
            print(f"Created directory: {directory}")
        
        # Initialize database
        print("Initializing database...")
        from init_database import create_tables
        create_tables("digital_fort.db")
        
        # Set proper permissions
        if os.name != 'nt':  # Not Windows
            os.chmod("digital_fort.db", 0o600)  # Read/write for owner only
            for directory in directories:
                os.chmod(directory, 0o755)
        
        print("\n✅ Digital Fort installation completed successfully!")
        print("\nNext steps:")
        print("1. Set your SECRET_KEY environment variable")
        print("2. Configure your email settings (if using email notifications)")
        print("3. Run: python app.py")
        print("4. Visit http://localhost:5000 in your browser")
        print("\nFor production deployment, see the documentation at:")
        print("https://docs.digitalfort.com/deployment/")
        
    except Exception as e:
        print(f"❌ Post-installation setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # Run post-install if called directly
    post_install()