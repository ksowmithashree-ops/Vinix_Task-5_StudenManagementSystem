# Student Management System

A responsive web application for managing student records, built with **Python (Flask)** and **SQLite**.

## Features
- Add, view, edit and delete students (full CRUD)
- Search by name/email, filter by course, sort by any column
- Dashboard stats: total students, average grade, top grade, courses
- Server-side validation (email format, unique email, grade 0-100, date)
- Responsive layout: table on desktop, card layout on mobile
- Modern dark UI with pure CSS (no frameworks)

## Tech Stack
| Layer | Technology |
|-------|------------|
| Backend | Python 3.9+, Flask |
| Database | SQLite (built in, auto-created) |
| Frontend | HTML5, CSS3 (Grid/Flexbox), vanilla JavaScript |

## Setup
```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

The database (`students.db`) is created automatically with sample data on first run.

## Project Structure
```
student_management_system/
├── app.py
├── requirements.txt
├── README.md
├── templates/   (base.html, index.html, form.html)
└── static/      (style.css, script.js)
```

## Database Schema
`students(id, name, email UNIQUE, course, grade, enrollment_date)`
