import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify

from db import init_db, save_chat, save_lead, get_all_leads, get_recent_chats
from llm_service import generate_assistant_reply
from automation import run_lead_automation

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key-change-in-prod")

init_db()


@app.route("/")
def index():
    recent_chats = list(reversed(get_recent_chats(limit=10)))
    return render_template("index.html", chats=recent_chats, lead_success=None)


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "Message cannot be empty."}), 400

    try:
        bot_reply = generate_assistant_reply(user_message)
        save_chat(user_message, bot_reply)
        return jsonify({"reply": bot_reply})
    except Exception as e:
        return jsonify({"error": f"Assistant error: {str(e)}"}), 500


@app.route("/submit-lead", methods=["POST"])
def submit_lead():
    name = (request.form.get("name") or "").strip()
    email = (request.form.get("email") or "").strip()
    phone = (request.form.get("phone") or "").strip()
    interest = (request.form.get("interest") or "").strip()
    message = (request.form.get("message") or "").strip()

    if not name or not email:
        recent_chats = list(reversed(get_recent_chats(limit=10)))
        return render_template(
            "index.html",
            chats=recent_chats,
            lead_success="Please enter at least your Name and Email.",
        )

    lead_payload = {
        "name": name,
        "email": email,
        "phone": phone,
        "interest": interest,
        "message": message,
    }

    automation_status = run_lead_automation(lead_payload)
    save_lead(name, email, phone, interest, message, automation_status)

    recent_chats = list(reversed(get_recent_chats(limit=10)))
    return render_template(
        "index.html",
        chats=recent_chats,
        lead_success=f"Thank you, {name}! Your details were saved ({automation_status}).",
    )


@app.route("/admin")
def admin():
    leads = get_all_leads()
    chats = get_recent_chats(limit=20)
    return render_template("admin.html", leads=leads, chats=chats, total_leads=len(leads))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)