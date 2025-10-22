# Job Portal

A comprehensive job portal built with Django featuring job applications, blog posting, and user management.

## Features

- User registration and authentication
- Job posting and application system
- Blog posting with content restrictions
- Real-time messaging system
- PDF download for job applications
- Email verification system

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd jobportal-master
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. For PDF download functionality, install WeasyPrint:
```bash
# On Windows:
pip install weasyprint

# On Ubuntu/Debian:
sudo apt-get install build-essential python3-dev python3-pip python3-setuptools python3-wheel python3-cffi libcairo2 libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info

# On macOS:
brew install cairo pango gdk-pixbuf libffi
pip install weasyprint
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create a superuser:
```bash
python manage.py createsuperuser
```

6. Run the development server:
```bash
python manage.py runserver
```

## Usage

- Register a new account
- Browse available jobs
- Apply for jobs with detailed application forms
- Download your applications as PDF
- Post blogs with content validation
- Connect with other users through messaging

## Content Restrictions

The blog posting system includes:
- Real-time content validation
- Restricted word filtering
- Character count limits
- Minimum content requirements
- Visual feedback for violations

## PDF Generation

Job applications can be downloaded as PDF files using WeasyPrint. If WeasyPrint is not available, the system falls back to HTML rendering. 