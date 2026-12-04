import sqlite3
from werkzeug.security import generate_password_hash
from flask import g

SAMPLES = [
("What courses are offered?", "Please contact the institute's admission office for the current list of courses. This is sample chatbot content; verify details with the college."),
("How can I apply for admission?", "For admission eligibility, dates and application steps, please contact the college admission office. This is sample guidance, not an official notice."),
("What are the college fees?", "Fees vary by course and academic year. Please confirm the latest fee structure with the college accounts or admission office."),
("Are scholarships available?", "Ask the college scholarship desk about current government and institute schemes, eligibility and deadlines."),
("What is the attendance requirement?", "Please check the current AKTU and institute attendance rules with your department. This sample answer is not an official policy."),
("When are examinations held?", "Examination schedules are announced through official AKTU and institute notices. Check the latest notice board."),
("Where can I find the academic calendar?", "Please refer to the latest official academic calendar issued by the institute or AKTU."),
("Does the college have a library?", "For library timings, membership and available resources, contact the institute library. Verify current details directly."),
("Is hostel accommodation available?", "Please contact the college office to confirm hostel availability, fees and rules for the current session."),
("Does the college provide placements?", "For verified placement statistics, recruiters and internships, contact the placement cell and request the latest report."),
("How can I contact the college?", "Please use the contact details published on the institute's official website or verified college documents."),
("Are there college events?", "For upcoming events, check official institute announcements and department notice boards.")
]

def get_db(path):
    if "db" not in g:
        g.db = sqlite3.connect(path)
        g.db.row_factory = sqlite3.Row
    return g.db

def init_db(path):
    db = sqlite3.connect(path)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS faqs(id INTEGER PRIMARY KEY AUTOINCREMENT, question TEXT NOT NULL, answer TEXT NOT NULL, is_sample INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS chat_history(id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, user_message TEXT, bot_reply TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS admin_users(id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password_hash TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS usage_stats(question TEXT PRIMARY KEY, hits INTEGER DEFAULT 0);
    """)
    count = db.execute("SELECT COUNT(*) FROM faqs").fetchone()[0]
    if count == 0:
        db.executemany("INSERT INTO faqs(question, answer, is_sample) VALUES (?, ?, 1)", SAMPLES)
    db.commit()
    db.close()

def ensure_admin(path):
    db = sqlite3.connect(path)
    username = __import__("os").getenv("ADMIN_USERNAME", "admin")
    password = __import__("os").getenv("ADMIN_PASSWORD", "ChangeMe123!")
    exists = db.execute("SELECT 1 FROM admin_users WHERE username=?", (username,)).fetchone()
    if not exists:
        db.execute("INSERT INTO admin_users(username, password_hash) VALUES (?, ?)",
                   (username, generate_password_hash(password)))
    db.commit()
    db.close()
