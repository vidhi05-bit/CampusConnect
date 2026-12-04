import re
import sqlite3
from difflib import SequenceMatcher

FALLBACK = ("I'm sorry, I couldn't find a reliable answer to that question. "
            "Please contact Rajshree Institute of Management and Technology, Bareilly, "
            "or ask the relevant department. College-specific details should be verified "
            "through official notices.")

def normalize(text):
    return re.sub(r"[^a-z0-9 ]", " ", text.lower()).strip()

def get_answer(message, db_path):
    db = sqlite3.connect(db_path)
    rows = db.execute("SELECT question, answer FROM faqs").fetchall()
    db.close()
    query = normalize(message)
    best_score, best_answer = 0, None
    for question, answer in rows:
        candidate = normalize(question)
        q_tokens, c_tokens = set(query.split()), set(candidate.split())
        overlap = len(q_tokens & c_tokens) / max(1, len(q_tokens | c_tokens))
        score = max(overlap, SequenceMatcher(None, query, candidate).ratio())
        if score > best_score:
            best_score, best_answer = score, answer
    if best_score >= 0.28:
        return best_answer, True
    return FALLBACK, False
