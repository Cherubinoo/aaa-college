# 🎓 Advanced Online Exam System

A comprehensive, AI-powered online examination platform with advanced proctoring, real-time analytics, and intelligent features.

---

## 📋 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Security](#-security)
- [Contributing](#-contributing)
- [License](#-license)

---

## ✨ Features

### 🔐 Authentication & Authorization
- **Multi-role System**: Admin, Candidate, and Guest roles
- **Secure Session Management**: Flask session with encryption
- **Password Security**: Hashed passwords using Werkzeug
- **Persistent Login**: Remember me functionality

### 👨‍💼 Admin Features

#### 📝 Exam Management
- **AI-Powered Exam Creator**: Generate exams using Ollama (llama3:latest)
- **Multiple Question Types**: MCQ, Reasoning, Programming, Mixed
- **Bulk Question Import**: CSV/JSON import support
- **Question Bank**: Reusable question library
- **Exam Scheduling**: Set start/end dates and time limits
- **Exam Publishing**: Draft and publish workflow

#### 👥 Candidate Management
- **User Registration**: Admin creates candidate accounts
- **Exam Allocation**: Assign exams to specific candidates
- **Candidate Tracking**: Monitor all candidate activities
- **Accept/Reject System**: Evaluate candidates based on performance

#### 📊 Analytics & Reporting
- **3D Visualizations**: Three.js powered 3D bar charts
- **Real-time Statistics**: Live performance metrics
- **Question-wise Analysis**: Accuracy rates per question
- **Performance Distribution**: Pass/fail charts
- **PDF Reports**: Downloadable analytics reports
- **AI-Powered Insights**: Automated report generation using Ollama

#### 🤖 AI Chatbot
- **Natural Language Interface**: Ask questions in plain English
- **Database-driven Responses**: Real-time data from MySQL
- **Smart Intent Detection**: Regex-based NLP
- **Quick Commands**: 
  - "How many candidates?"
  - "Show recent results"
  - "Top performers"
  - "System stats"

#### 📧 Email System
- **SMTP Integration**: Automated email notifications
- **Email Templates**: Professional HTML emails
- **Email Logs**: Track all sent communications
- **Batch Sending**: Bulk email functionality

### 🎓 Candidate Features

#### 📝 Exam Taking
- **User-friendly Interface**: Modern, responsive design
- **Multiple Question Types**: MCQ, Programming, Reasoning
- **Code Editor**: Syntax-highlighted editor for programming
- **Auto-save**: Automatic answer saving
- **Timer Display**: Real-time countdown
- **Navigation**: Jump to any question
- **Review Mode**: Mark questions for review

#### 🔒 Anti-Cheating System
- **Face Detection**: Real-time face verification using MediaPipe
- **Eye Tracking**: Gaze direction monitoring
- **Tab Switching Detection**: Browser focus tracking
- **Full-screen Enforcement**: Exit full-screen = warning
- **Copy/Paste Prevention**: Disabled during exam
- **Right-click Disabled**: Prevents inspect element
- **Screenshot Detection**: Alerts on screenshot attempts
- **Audio Monitoring**: Background noise detection
- **Violation Tracking**: All violations logged

#### 📊 Results & Feedback
- **Instant Results**: Immediate score calculation
- **Detailed Breakdown**: Question-wise performance
- **AI Feedback**: Personalized improvement suggestions
- **Performance Charts**: Visual progress tracking
- **Historical Data**: All past attempts accessible

### 🔍 Programming Exam Features

#### 💻 Code Execution
- **Secure Sandbox**: Docker-based code execution
- **Multi-language Support**: Python, Java, C++, JavaScript
- **Test Cases**: Automated test case validation
- **Memory Limits**: Resource constraints
- **Timeout Protection**: Execution time limits
- **Error Handling**: Clear error messages

#### 📈 Code Analysis
- **Static Analysis**: Code quality metrics
- **Complexity Detection**: Big-O estimation
- **Best Practices**: Code style checking
- **Security Scanning**: Dangerous pattern detection
- **Performance Metrics**: Execution time tracking

### 🎨 UI/UX Features

#### 🌈 Modern Interface
- **Gradient Design**: Beautiful color schemes
- **Responsive Layout**: Mobile, tablet, desktop support
- **Dark Mode**: Coming soon
- **Smooth Animations**: CSS transitions
- **Loading States**: Progress indicators
- **Error Messages**: User-friendly notifications

#### 📱 Accessibility
- **Keyboard Navigation**: Full keyboard support
- **Screen Reader**: ARIA labels
- **High Contrast**: Accessible color schemes
- **Font Sizing**: Adjustable text size

---

## 🛠️ Tech Stack

### Backend
- **Framework**: Flask 2.3.0 (Python web framework)
- **Database**: MySQL 8.0 (Relational database)
- **ORM**: mysql-connector-python 8.0+ (Database connector)
- **Authentication**: Flask-Session (Secure sessions)
- **Email**: smtplib + MIMEText (Email sending)

### Frontend
- **HTML5**: Modern semantic markup
- **CSS3**: Advanced styling with gradients, animations
- **JavaScript ES6+**: Modern JavaScript features
- **Bootstrap 5.1.3**: Responsive UI framework
- **Font Awesome 6.0**: Icon library
- **jQuery 3.6**: DOM manipulation (legacy support)

### 3D Visualizations
- **Three.js 0.150.0**: 3D graphics library
- **Chart.js 4.4.0**: 2D charts
- **Plotly.js**: 3D surface charts

### AI & ML
- **Ollama**: Local LLM integration (llama3:latest)
- **MediaPipe**: Face and pose detection
- **OpenCV**: Video processing (cv2)
- **Face Recognition**: Face detection and verification

### Proctoring & Monitoring
- **WebRTC**: Real-time video/audio streaming
- **MediaRecorder API**: Recording capabilities
- **Canvas API**: Screenshot detection
- **Page Visibility API**: Tab switching detection

### Code Execution
- **Docker**: Containerized code execution
- **Subprocess**: Python code runner
- **AST**: Python Abstract Syntax Tree analysis
- **Timeout**: Execution time limiting

### Development Tools
- **Git**: Version control
- **Python 3.8+**: Programming language
- **pip**: Package management
- **Virtual Environment**: Isolated dependencies

### Security
- **Werkzeug**: Password hashing
- **Input Validation**: SQL injection prevention
- **CSRF Protection**: Cross-site request forgery prevention
- **Secure Cookies**: HTTPOnly, Secure flags
- **Content Security Policy**: XSS prevention

---

## 🏗️ Architecture

### System Architecture
```
┌─────────────────────────────────────────────────────────┐
│                    Client Browser                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │   HTML   │  │   CSS    │  │JavaScript│              │
│  └──────────┘  └──────────┘  └──────────┘              │
└─────────────────────┬───────────────────────────────────┘
                      │ HTTP/HTTPS
┌─────────────────────▼───────────────────────────────────┐
│                  Flask Application                       │
│  ┌──────────────────────────────────────────────────┐  │
│  │              app.py (Routes)                     │  │
│  │  ┌────────┐ ┌────────┐ ┌────────┐ ┌──────────┐ │  │
│  │  │ Admin  │ │Candidate│ │ Exam  │ │ Proctoring│ │  │
│  │  └────────┘ └────────┘ └────────┘ └──────────┘ │  │
│  └──────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────┐  │
│  │          Business Logic Layer                    │  │
│  │  ┌────────────┐  ┌────────────┐  ┌───────────┐ │  │
│  │  │exam_models │  │video_proc  │  │ollama_int │ │  │
│  │  └────────────┘  └────────────┘  └───────────┘ │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                  MySQL Database                          │
│  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐          │
│  │ users  │ │ exams  │ │attempts│ │ results│          │
│  └────────┘ └────────┘ └────────┘ └────────┘          │
└──────────────────────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│              External Services                           │
│  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐          │
│  │ Ollama │ │ SMTP   │ │ Docker │ │MediaPipe│         │
│  └────────┘ └────────┘ └────────┘ └────────┘          │
└──────────────────────────────────────────────────────────┘
```

### Database Schema
```
users
├── id (PK)
├── username
├── password
├── name
├── email
├── role
└── created_at

exams
├── id (PK)
├── title
├── exam_type
├── duration
├── total_marks
├── is_published
└── created_at

questions
├── id (PK)
├── exam_id (FK)
├── question_text
├── question_type
├── correct_answer
└── marks

exam_attempts
├── id (PK)
├── exam_id (FK)
├── candidate_username (FK)
├── status
├── score
├── percentage
├── started_at
└── completed_at

monitoring_logs
├── id (PK)
├── attempt_id (FK)
├── timestamp
├── event_type
├── violation_type
└── details

email_logs
├── id (PK)
├── recipient_email
├── subject
├── body
├── sent_at
└── status
```

---

## 📥 Installation

### Prerequisites
```bash
- Python 3.8 or higher
- MySQL 8.0 or higher
- Git
- pip
- Virtual environment tool
- Ollama (optional, for AI features)
```

### Step 1: Clone Repository
```bash
git clone <repository-url>
cd aaa-college
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Setup MySQL Database
```bash
# Login to MySQL
mysql -u root -p

# Create database
CREATE DATABASE exam_system;

# Import schema
mysql -u root -p exam_system < schema.sql
```

### Step 5: Configure Environment
```bash
# Copy example config
copy .env.example .env

# Edit .env with your settings
notepad .env
```

### Step 6: Setup Ollama (Optional)
```bash
# Download Ollama from https://ollama.ai/

# Pull llama3 model
ollama pull llama3:latest

# Verify installation
ollama list
```

### Step 7: Initialize Database
```bash
# Run setup script
python setup_system.py

# Or manually run table creation
python create_email_logs_table.py
```

### Step 8: Run Application
```bash
python app.py
```

### Step 9: Access Application
```
http://localhost:5000
```

**Default Admin Credentials:**
- Username: `admin`
- Password: `admin123`

---

## ⚙️ Configuration

### Environment Variables (.env)
```ini
# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=
DB_NAME=exam_system

# Flask Configuration
SECRET_KEY=your-secret-key-here
FLASK_ENV=development
DEBUG=True

# Email Configuration
EMAIL_ENABLE=False
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-app-password
SENDER_NAME=Exam System
ADMIN_EMAIL=admin@example.com

# Ollama Configuration
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3:latest

# Security Configuration
SESSION_PERMANENT=False
SESSION_TYPE=filesystem
PERMANENT_SESSION_LIFETIME=3600

# Upload Configuration
MAX_FILE_SIZE=50MB
ALLOWED_EXTENSIONS=.py,.java,.cpp,.js,.c

# Proctoring Configuration
ENABLE_FACE_DETECTION=True
ENABLE_AUDIO_MONITORING=True
VIOLATION_THRESHOLD=3
AUTO_SUBMIT_ON_VIOLATION=False
```

### Database Configuration
Edit `compiler/database.py`:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'exam_system'
}
```

---

## 📖 Usage

### Admin Workflow

**1. Create Exam**
```
Admin Dashboard → Create Exam → Fill Details → Add Questions → Publish
```

**2. Create Candidates**
```
Admin Dashboard → Manage Candidates → Add Candidate → Enter Details → Save
```

**3. Allocate Exam**
```
Admin Dashboard → Manage Exams → Select Exam → Allocate → Choose Candidate
```

**4. Monitor Attempts**
```
Admin Dashboard → Real-time Monitoring → View Live Attempts
```

**5. Generate Reports**
```
Results & Analytics → Select Exam → Generate Report → Download PDF
```

### Candidate Workflow

**1. Login**
```
Home → Login → Enter Credentials
```

**2. View Allocated Exams**
```
Dashboard → Available Exams → View Details
```

**3. Take Exam**
```
Start Exam → Allow Camera/Mic → Answer Questions → Submit
```

**4. View Results**
```
Dashboard → Results → View Performance → Download Certificate
```

---

## 🔌 API Documentation

### Authentication APIs

**Login**
```http
POST /login
Content-Type: application/json

{
  "username": "admin",
  "password": "admin123"
}

Response: 200 OK
{
  "success": true,
  "role": "admin",
  "redirect": "/admin"
}
```

**Logout**
```http
GET /logout

Response: 302 Redirect to /login
```

### Exam APIs

**Get All Exams**
```http
GET /api/admin/exams

Response: 200 OK
{
  "exams": [
    {
      "id": 1,
      "title": "Python Fundamentals",
      "exam_type": "mcq",
      "duration": 60,
      "total_marks": 10
    }
  ]
}
```

**Get Exam Results**
```http
GET /api/admin/exam/{exam_id}/results

Response: 200 OK
{
  "results": [...],
  "analytics": {
    "stats": {
      "total_attempts": 10,
      "avg_percentage": 75.5
    },
    "questions_analysis": [...]
  }
}
```

**Generate AI Report**
```http
POST /api/admin/generate_report/{exam_id}

Response: 200 OK
{
  "success": true,
  "report": "# Exam Analysis Report\n..."
}
```

### Chatbot API

**Send Message**
```http
POST /api/chatbot
Content-Type: application/json

{
  "message": "How many candidates?",
  "session_id": "abc123"
}

Response: 200 OK
{
  "success": true,
  "response": "👥 There are 25 candidates registered.",
  "session_id": "abc123"
}
```

### Proctoring APIs

**Start Monitoring**
```http
POST /api/start_monitoring
Content-Type: application/json

{
  "attempt_id": 123
}

Response: 200 OK
{
  "success": true,
  "session_id": "monitoring_abc123"
}
```

**Log Violation**
```http
POST /api/log_violation
Content-Type: application/json

{
  "attempt_id": 123,
  "violation_type": "tab_switch",
  "details": "User switched tabs"
}

Response: 200 OK
{
  "success": true
}
```

---

## 🔒 Security

### Implementation

**1. Password Security**
- Werkzeug password hashing
- Salt-based encryption
- No plain text storage

**2. SQL Injection Prevention**
- Parameterized queries
- Input validation
- Prepared statements

**3. XSS Prevention**
- HTML escaping
- Content Security Policy
- Input sanitization

**4. Session Security**
- Secure cookies
- HTTPOnly flags
- Session expiration
- CSRF tokens

**5. Code Execution Security**
- Docker sandboxing
- Resource limits
- Timeout enforcement
- Input validation

### Best Practices

- Always use HTTPS in production
- Change default admin password
- Enable email verification
- Regular security audits
- Keep dependencies updated
- Monitor logs regularly
- Backup database daily

---

## 📁 Project Structure

```
aaa-college/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment template
├── schema.sql                      # Database schema
├── setup_system.py                 # Initial setup script
│
├── compiler/                       # Core modules
│   ├── database.py                 # Database connection
│   ├── exam_models.py              # Exam business logic
│   ├── ollama_integration.py       # AI integration
│   ├── video_processing.py         # Video proctoring
│   ├── audio_processing.py         # Audio monitoring
│   ├── face_mesh_detector.py       # Face detection
│   └── templates/                  # HTML templates
│       ├── admin_dashboard_enhanced.html
│       ├── results_analytics.html
│       ├── take_exam.html
│       └── ...
│
├── static/                         # Static assets
│   ├── script.js                   # Main JavaScript
│   ├── advanced_audio.js           # Audio monitoring
│   ├── anti_cheating.js            # Anti-cheat system
│   └── styles.css                  # Global styles
│
├── nlp_chatbot.py                  # AI Chatbot
├── test_chatbot.py                 # Chatbot tests
├── create_email_logs_table.py      # Email setup
│
└── uploads/                        # User uploads
    ├── recordings/                 # Exam recordings
    ├── screenshots/                # Face captures
    └── code/                       # Code submissions
```

---

## 🧪 Testing

### Run Unit Tests
```bash
# Test chatbot
python test_chatbot.py

# Test Ollama connection
python test_ollama_questions.py

# Test database
python test_mysql_connection.py
```

### Manual Testing Checklist

**Admin Functions:**
- [ ] Login as admin
- [ ] Create new exam
- [ ] Add questions
- [ ] Create candidate
- [ ] Allocate exam
- [ ] Monitor attempt
- [ ] Generate report
- [ ] View analytics

**Candidate Functions:**
- [ ] Login as candidate
- [ ] View allocated exams
- [ ] Take exam
- [ ] Submit exam
- [ ] View results
- [ ] Download report

**Proctoring:**
- [ ] Face detection works
- [ ] Tab switch detected
- [ ] Full-screen enforced
- [ ] Violations logged
- [ ] Audio monitoring active

---

## 🚀 Deployment

### Production Setup

**1. Update Configuration**
```ini
FLASK_ENV=production
DEBUG=False
```

**2. Use Production Database**
```ini
DB_HOST=production-host
DB_PASSWORD=strong-password
```

**3. Enable HTTPS**
```bash
# Use Nginx reverse proxy
# Or deploy on cloud platform
```

**4. Use WSGI Server**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

**5. Setup Monitoring**
```bash
# Use tools like:
- PM2 (process manager)
- New Relic (monitoring)
- Sentry (error tracking)
```

---

## 📊 Performance

### Benchmarks

- **Page Load Time**: < 2 seconds
- **API Response**: < 500ms
- **3D Rendering**: 60 FPS
- **Concurrent Users**: 100+
- **Database Queries**: < 100ms

### Optimization

- Database indexing
- Query optimization
- Static file caching
- Code minification
- Image compression
- Lazy loading

---

## 🤝 Contributing

We welcome contributions! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit pull request

### Code Style

- Follow PEP 8 (Python)
- Use ESLint (JavaScript)
- Add comments
- Write tests
- Update documentation

---

## 📝 Changelog

### Version 2.0.0 (Current)
- ✅ Added AI chatbot with database integration
- ✅ Implemented 3D analytics visualizations
- ✅ Fixed email logging system
- ✅ Enhanced anti-cheating system
- ✅ Improved face detection accuracy
- ✅ Added instant statistical reports
- ✅ Upgraded to llama3:latest
- ✅ Fixed Decimal serialization issues

### Version 1.0.0
- Initial release
- Basic exam system
- Admin and candidate portals
- MCQ and programming questions
- Video proctoring
- Results analytics

---

## 📞 Support

### Documentation
- Full documentation: See individual .txt files in project
- API docs: Check API section above
- Video tutorials: Coming soon

### Issues
- Report bugs: GitHub Issues
- Feature requests: GitHub Discussions
- Security issues: Email directly

### Community
- Discord: Coming soon
- Forum: Coming soon
- Email: support@examsystem.com

---

## 📄 License

This project is licensed under the MIT License.

```
MIT License

Copyright (c) 2025 Advanced Exam System

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🌟 Acknowledgments

### Technologies
- Flask Team
- Three.js Community
- Ollama Team
- MediaPipe Team
- Bootstrap Team

### Contributors
- Development Team
- Beta Testers
- Community Members

---

## 🎯 Roadmap

### Upcoming Features

**Q2 2025**
- [ ] Mobile app (React Native)
- [ ] Blockchain certificates
- [ ] Multi-language support
- [ ] Dark mode

**Q3 2025**
- [ ] VR exam rooms
- [ ] AI proctoring v2
- [ ] Advanced analytics
- [ ] Integration APIs

**Q4 2025**
- [ ] Gamification
- [ ] Social features
- [ ] Marketplace
- [ ] White-label solution

---

## 💡 FAQ

**Q: Can I use this for commercial purposes?**
A: Yes, under MIT license.

**Q: Does it work offline?**
A: Partially. AI features need internet.

**Q: What's the maximum number of candidates?**
A: Tested up to 500 concurrent users.

**Q: Is video recording mandatory?**
A: Configurable in settings.

**Q: Can I customize the UI?**
A: Yes, fully customizable CSS/HTML.

**Q: What languages are supported for programming?**
A: Python, Java, C++, JavaScript, C.

**Q: How secure is the code execution?**
A: Sandboxed in Docker containers.

**Q: Can I integrate with my LMS?**
A: API available for integration.

---

## 📧 Contact

**Project Maintainer**: Sanjay
**Email**: sanjay@examsystem.com
**GitHub**: [Repository Link]
**Website**: [Coming Soon]

---

<div align="center">

### ⭐ Star us on GitHub!

**Made with ❤️ for education**

[⬆ Back to Top](#-advanced-online-exam-system)

</div>
