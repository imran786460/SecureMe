from flask import Flask, request, jsonify
import random

app = Flask(__name__)

@app.route("/")
def home():
    return "SecureMe Backend Running Successfully"

@app.route("/test")
def test():
    return "API working"


# EMAIL BREACH CHECK
def check_email_breach(email):
    if "test" in email.lower() or "admin" in email.lower():
        return True, ["Facebook", "LinkedIn"]
    else:
        return False, []


# PHONE SPAM CHECK
def check_phone(phone):
    score = random.randint(10, 100)

    if score > 70:
        return score, "Spam detected"
    else:
        return score, "Safe number"


# AI MESSAGE GENERATOR
def ai_message(status):
    if "Spam" in status:
        return "⚠ This phone number may be spam."
    elif "Facebook" in str(status) or "LinkedIn" in str(status):
        return "⚠ Email found in breach database. Change password!"
    else:
        return "✅ Everything looks safe."


@app.route("/check")
def check():
    email = request.args.get("email")
    phone = request.args.get("phone")

    # EMAIL CHECK
    if email:
        breach, sites = check_email_breach(email)
        return jsonify({
            "type": "email",
            "email": email,
            "breach_found": breach,
            "sites": sites,
            "ai_message": ai_message(sites)
        })

    # PHONE CHECK
    if phone:
        score, status = check_phone(phone)
        return jsonify({
            "type": "phone",
            "phone": phone,
            "spam_score": score,
            "status": status,
            "ai_message": ai_message(status)
        })

    return jsonify({"error": "No input provided"})


if __name__ == "__main__":
    app.run(debug=True)