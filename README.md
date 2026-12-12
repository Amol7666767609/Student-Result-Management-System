# Student Result Management System

**Prepared for:** Amol Gokul Jadhav  
**Technology:** Python, Flask, SQLite, HTML5, CSS3, Bootstrap 5

## Features
- Admin dashboard with student count, pass/fail count and average percentage.
- Add, edit and delete student records (delete requires browser confirmation).
- Five subjects and marks per student, with server-side validation.
- Automatic total, percentage, grade and pass/fail calculation.
- Search by roll number and a printable individual result card.
- Responsive Bootstrap interface and a preloaded demonstration record.

## Grade calculation
A student fails if any subject mark is below 35. Otherwise: O (90+), A+ (80–89.99), A (70–79.99), B+ (60–69.99), B (50–59.99), C (40–49.99), D (below 40).

## Run locally
1. Install Python 3.10 or newer.
2. Extract this ZIP and open a terminal in `Student_Result_Management_System`.
3. Create and activate a virtual environment (recommended):
   - Windows: `py -m venv venv` then `venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv venv` then `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Start the application: `python app.py`
6. Open `http://127.0.0.1:5000` in your browser.

The SQLite database is created automatically on first start. If the database already contains records, the demo record is not duplicated.

## Notes
- The default Flask secret key is for local college demonstration only. Change it before deployment.
- Flask debug mode is enabled for local development. Turn it off for production.
- This is a mini-project admin demo, not a production-secured student information system.
