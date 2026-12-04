import os
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from werkzeug.security import check_password_hash
from database import init_db, get_db, ensure_admin
from chatbot import get_answer

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-only-change-this-secret")
    app.config["DATABASE"] = os.path.join(app.root_path, "campusconnect.db")
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    with app.app_context():
        init_db(app.config["DATABASE"])
        ensure_admin(app.config["DATABASE"])

    @app.get("/")
    def home():
        return render_template("chatbot.html")

    @app.post("/api/chat")
    def chat():
        data = request.get_json(silent=True) or {}
        message = str(data.get("message", "")).strip()[:1000]
        if not message:
            return jsonify({"error": "Please enter a question."}), 400
        answer, matched = get_answer(message, app.config["DATABASE"])
        db = get_db(app.config["DATABASE"])
        db.execute("INSERT INTO chat_history(session_id, user_message, bot_reply) VALUES (?, ?, ?)",
                   (session.get("chat_id", "anonymous"), message, answer))
        db.execute("INSERT INTO usage_stats(question, hits) VALUES (?, 1) ON CONFLICT(question) DO UPDATE SET hits=hits+1",
                   (message.lower(),))
        db.commit()
        return jsonify({"answer": answer, "matched": matched})

    @app.post("/api/clear")
    def clear():
        db = get_db(app.config["DATABASE"])
        db.execute("DELETE FROM chat_history WHERE session_id=?", (session.get("chat_id", "anonymous"),))
        db.commit()
        return jsonify({"ok": True})

    @app.get("/admin/login")
    def admin_login():
        return render_template("admin.html", logged_in=False)

    @app.post("/admin/login")
    def admin_login_post():
        data = request.form
        db = get_db(app.config["DATABASE"])
        user = db.execute("SELECT * FROM admin_users WHERE username=?", (data.get("username", ""),)).fetchone()
        if user and check_password_hash(user["password_hash"], data.get("password", "")):
            session["admin"] = user["username"]
            return redirect(url_for("admin"))
        flash("Invalid username or password.")
        return redirect(url_for("admin_login"))

    @app.get("/admin/logout")
    def admin_logout():
        session.pop("admin", None)
        return redirect(url_for("admin_login"))

    @app.get("/admin")
    def admin():
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        db = get_db(app.config["DATABASE"])
        faqs = db.execute("SELECT * FROM faqs ORDER BY id DESC").fetchall()
        stats = db.execute("SELECT COUNT(*) AS total FROM chat_history").fetchone()["total"]
        return render_template("admin.html", logged_in=True, faqs=faqs, total=stats)

    @app.post("/admin/faq")
    def save_faq():
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        question = request.form.get("question", "").strip()[:500]
        answer = request.form.get("answer", "").strip()[:2000]
        if question and answer:
            db = get_db(app.config["DATABASE"])
            db.execute("INSERT INTO faqs(question, answer, is_sample) VALUES (?, ?, 0)", (question, answer))
            db.commit()
        return redirect(url_for("admin"))

    @app.post("/admin/faq/delete/<int:faq_id>")
    def delete_faq(faq_id):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        db = get_db(app.config["DATABASE"])
        db.execute("DELETE FROM faqs WHERE id=?", (faq_id,))
        db.commit()
        return redirect(url_for("admin"))

    return app

app = create_app()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=False)
