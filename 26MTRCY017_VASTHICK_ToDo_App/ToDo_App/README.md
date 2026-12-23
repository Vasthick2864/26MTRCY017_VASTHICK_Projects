# To-Do List App

A web-based task manager built with Python, Flask and SQLite.

## Features
- Add, edit and delete tasks
- Mark tasks done or not done
- Priority (High, Medium, Low) and optional due date; overdue dates shown in red
- Filter by All, Pending or Done
- Tasks are saved in a local database

## Run
    python -m venv venv
    venv\Scripts\activate        # Windows
    source venv/bin/activate     # Linux / macOS
    pip install -r requirements.txt
    python main.py

Open http://127.0.0.1:5000

## Test
    python -m unittest discover tests
