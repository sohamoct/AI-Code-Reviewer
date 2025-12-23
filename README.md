🤖 AI Code Reviewer (Gemini 2.5 Flash)

An AI-powered full-stack web application that analyzes uploaded source code files and provides structured, professional code reviews using Google Gemini 2.5 Flash.
The system helps developers quickly identify bugs, improve readability, follow best practices, and enhance overall code quality.

📂 Project Structure (Actual)

This README strictly follows your current folder structure:

AI-CODE-REVIEWER/
│
├── backend/
│   ├── main.py
│   ├── gemini_service.py
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── node_modules/
│   ├── public/
│   ├── src/
│   │   ├── apiService.js
│   │   ├── App.js
│   │   ├── App.css
│   │   ├── App.test.js
│   │   ├── index.js
│   │   ├── index.css
│   │   ├── logo.svg
│   │   ├── reportWebVitals.js
│   │   └── setupTests.js
│   ├── .env
│   ├── package.json
│   └── package-lock.json
│
├── .gitignore
└── README.md

🚀 Features

📤 Upload source code files (.py, .js, etc.)

🧠 AI-based code review using Gemini 2.5 Flash

📊 Structured feedback:

Code quality

Best practices

Readability

Potential bugs

Optimization suggestions

⚡ Fast responses (typically under 10 seconds)

🌐 React + FastAPI architecture

🔐 Secure API key handling via environment variables

🛠 Tech Stack
Frontend

React (Create React App)

Axios for API calls

CSS for styling

Backend

Python FastAPI

Google Gemini API (Gemini 2.5 Flash)

python-dotenv

🧠 AI Model Details

Model Used: gemini-2.5-flash

SDK: google-generativeai (official Google SDK)

Why Gemini 2.5 Flash?

Low latency

Strong code-understanding capability

Cost-effective for frequent requests

Official documentation:
https://ai.google.dev/gemini-api/docs

⚙️ Backend Setup (FastAPI)
1️⃣ Install Dependencies
cd backend
pip install -r requirements.txt


No virtual environment is used.

2️⃣ Environment Variables

Create the file:

backend/.env

GEMINI_API_KEY=YOUR_REAL_API_KEY_HERE
HOST=0.0.0.0
PORT=8000
FRONTEND_URL=http://localhost:3000


⚠️ Important:

Do not use quotes

Do not add spaces

Restart backend after editing

3️⃣ Run Backend
python main.py


Backend endpoints:

API: http://localhost:8000

Swagger Docs: http://localhost:8000/docs

FastAPI reference:
https://fastapi.tiangolo.com

⚛️ Frontend Setup (React)
4️⃣ Frontend Environment File

Create:

frontend/.env

REACT_APP_API_URL=http://localhost:8000

5️⃣ Install Frontend Dependencies
cd frontend
npm install

6️⃣ Start Frontend
npm start


Frontend runs at:

http://localhost:3000


React documentation:
https://react.dev

🔁 Application Flow
User uploads file
      ↓
React Frontend (apiService.js)
      ↓
FastAPI Backend
      ↓
Gemini 2.5 Flash
      ↓
Structured Code Review
      ↓
Displayed in UI

✅ Verification Checklist

Backend console shows:

Using Gemini Model: gemini-2.5-flash


Frontend loads without errors

Backend status reachable from frontend

File upload returns AI-generated review

Errors handled cleanly

🔐 Security Practices

API key stored only in backend/.env

.env excluded via .gitignore

No secrets exposed to frontend

File validation on backend

🌱 Future Enhancements

GitHub Pull Request review integration

Authentication & review history

Custom rule-based reviews

Export reviews (PDF / Markdown)

Rate limiting and caching

Analytics dashboard

🎯 Ideal Use Cases

Students learning clean coding

Developers wanting instant feedback

Hackathon or portfolio projects

Automated pre-review before PRs

📚 References

Google Gemini API
https://ai.google.dev

FastAPI Documentation
https://fastapi.tiangolo.com

React Documentation
https://react.dev

⭐ Notes

Uses Gemini 2.5 Flash only

No experimental or deprecated models

No virtual environment required

Matches exact project structure

Production-ready foundation