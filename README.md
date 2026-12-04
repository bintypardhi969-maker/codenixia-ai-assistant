# Codexinia AI Assistant

An AI-Powered Business Automation Assistant built with Python and Flask featuring an AI chat assistant, automated lead capture, workflow execution, and an admin dashboard.

## Live Demo & Links
- *Live Hosted App:* https://codenixia-ai-assistant-ir07.onrender.com
- *GitHub Repository:* https://github.com/bintypardhi969-maker/codenixia-ai-assistant

## Key Features
- *AI Chat Assistant:* Answers customer and business queries dynamically using LLM integration.
- *Automated Lead Capture:* Captures and stores user details (name, email, phone, inquiry) automatically.
- *Workflow Execution:* Triggers follow-ups, booking/consultation workflows, and automated actions based on user intent.
- *Admin Dashboard:* View and manage captured leads, chat logs, and workflow statuses in one place.

## Tech Stack
- *Backend:* Python, Flask, Gunicorn
- *AI / LLM Integration:* Gemini / LLM API (llm_service.py)
- *Automation Engine:* Custom Python workflow module (automation.py)
- *Database:* SQLite / Python DB layer (db.py)
- *Frontend:* HTML, CSS (Jinja2 templates/)
- *Deployment:* Render Cloud Platform

## Project Structure
```text
codenixia-ai-assistant/
├── app.py              # Main Flask application and API/web routes
├── automation.py       # Lead capture and automated workflow logic
├── db.py               # Database initialization, queries, and storage
├── llm_service.py      # AI/LLM API integration and response generation
├── requirements.txt    # Python dependencies
└── templates/          # Frontend HTML pages (chat interface & admin dashboard)
