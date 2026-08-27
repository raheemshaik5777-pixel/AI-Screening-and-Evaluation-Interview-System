# 🤖 AI Interview Screening System

An AI-assisted technical interview platform built with **Streamlit, Python, SQLite, Gemini, OpenCV, and YOLO**.

The application collects candidate details, presents role-oriented interview questions, evaluates coding/technical answers with Gemini when configured, stores interview results in SQLite, and provides webcam-based integrity signals such as face counting and mobile-phone detection.

> **Portfolio project:** this repository is designed to demonstrate Python application architecture, AI integration, database design, computer vision, testing, and Git/GitHub practices.

## ✨ Features

- Candidate registration
- Role-aware interview question selection
- MCQ scoring
- AI-assisted technical/coding evaluation
- SQLite persistence
- Final interview score
- Admin result dashboard
- Browser-side copy/paste/right-click/focus-change signals
- Webcam face-count detection
- YOLO-based mobile-phone detection
- Local fallback scoring when Gemini is unavailable
- Automated test scaffold with pytest

## 🧰 Tech Stack

| Area | Technology |
|---|---|
| UI | Streamlit |
| WebRTC camera | streamlit-webrtc |
| Backend | Python |
| AI evaluation | Google Gemini |
| Computer vision | OpenCV + Haar Cascade |
| Object detection | Ultralytics YOLOv8 |
| Database | SQLite |
| Configuration | python-dotenv |
| Testing | pytest |

## 📁 Project Structure

```text
ai-interview-screening-system/
├── app.py
├── config.py
├── security_monitor.py
├── yolov8n.pt
├── haarcascade_frontalface_default.xml
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── LICENSE
├── .streamlit/
│   └── config.toml
├── utils/
│   ├── __init__.py
│   ├── ai_utils.py
│   └── db_ops.py
├── tests/
│   └── test_phone_detection.py
└── instance/
    └── interview.db        # created automatically; not committed
```

## 🚀 Run Locally

### 1. Clone

```bash
git clone https://github.com/<your-username>/ai-interview-screening-system.git
cd ai-interview-screening-system
```

### 2. Create a virtual environment

**Windows**

```powershell
python -m venv .venv
.venv\Scripts\activate
```

**macOS/Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and add your Gemini API key if you want cloud AI evaluation.

```text
GEMINI_API_KEY=your_key_here
SECRET_KEY=your_random_secret
ADMIN_USER=admin
ADMIN_PASS=your_admin_password
```

### 5. Verify the YOLO model

The project expects:

```text
yolov8n.pt
```

in the repository root. If you do not want to commit the model binary, remove it from Git and add a documented model-download step instead.

### 6. Run the application

```bash
streamlit run app.py
```

The application will be available at the local Streamlit URL shown in your terminal.

## 🧪 Run Tests

```bash
pytest -q
```

The current test suite verifies that the face-detection pipeline can process a blank webcam frame.

## 🔐 Security

**Never commit secrets.**

- `.env` is ignored by Git.
- Use Streamlit Secrets or your deployment platform's secret manager in production.
- Change the default admin password.
- Do not use the development `SECRET_KEY` in production.
- Candidate information and interview responses are sensitive application data; secure the database and deployment appropriately.

## ⚠️ Important Project Limitations

This is an AI-assisted screening prototype, not a fully autonomous hiring system.

- Face and phone detection can produce false positives/false negatives.
- Browser JavaScript controls cannot guarantee that a candidate cannot use another device or application.
- AI evaluation is probabilistic and should be reviewed by a human.
- The current database is local SQLite and is intended for development/demo use.
- Camera access requires browser permission and may behave differently across deployment environments.
- The project should not be used as the sole basis for employment decisions.

## ☁️ Streamlit Deployment

For a deployment:

1. Push the repository to GitHub.
2. Create a Streamlit app pointing to `app.py`.
3. Add secrets through the deployment platform.
4. Make sure the YOLO model is available to the deployed application.
5. Test webcam/WebRTC behavior on the deployed HTTPS URL.

Example secrets:

```toml
GEMINI_API_KEY = "your_key"
SECRET_KEY = "your_production_secret"
ADMIN_USER = "admin"
ADMIN_PASS = "strong_password"
```

## 🔄 Suggested Git Workflow

```bash
git init
git add .
git status
git commit -m "feat: add AI interview screening system"
git branch -M main
git remote add origin https://github.com/<your-username>/ai-interview-screening-system.git
git push -u origin main
```

Before pushing, always verify:

```bash
git status
git diff --cached
```

and confirm that `.env` and the local `instance/` database are not staged.

## 🛣️ Future Improvements

- Interview timers and question-level time limits
- Stronger authentication and password hashing
- Candidate result PDF export
- Persistent integrity-event logging
- More role-specific question banks
- Human-review workflow
- Better model loading/download management
- Docker support
- CI with GitHub Actions
- Production database such as PostgreSQL
- Accessibility and multilingual support

## 📜 License

See `LICENSE`.
