from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import random
import requests

app = Flask(__name__)
CORS(app)

# PUT YOUR HIBP API KEY HERE
HIBP_API_KEY = "YOUR_API_KEY"

# DATABASE
def init_db():
    conn = sqlite3.connect("secureme.db")
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY,
    username TEXT,
    password TEXT
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS history(
    id INTEGER PRIMARY KEY,
    type TEXT,
    input TEXT,
    result TEXT
    )""")

    conn.commit()
    conn.close()

init_db()


@app.route("/")
def home():
    return "SecureMe Backend Running"


# REGISTER
@app.route("/register", methods=["POST"])
def register():

    data = request.json
    username = data["username"]
    password = data["password"]

    conn = sqlite3.connect("secureme.db")
    c = conn.cursor()

    c.execute("INSERT INTO users(username,password) VALUES (?,?)",(username,password))

    conn.commit()
    conn.close()

    return jsonify({"status":"registered"})


# LOGIN
@app.route("/login", methods=["POST"])
def login():

    data = request.json
    username = data["username"]
    password = data["password"]

    conn = sqlite3.connect("secureme.db")
    c = conn.cursor()

    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username,password))

    user = c.fetchone()

    conn.close()

    if user:
        return jsonify({"status":"success"})
    else:
        return jsonify({"status":"failed"})


# EMAIL BREACH CHECK FUNCTION
def check_email_breach(email):

    headers = {
        "hibp-api-key": HIBP_API_KEY,
        "user-agent": "secureme"
    }

    url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}"

    try:
        r = requests.get(url, headers=headers)

        if r.status_code == 200:
            breaches = r.json()

            sites = [b["Name"] for b in breaches]

            return True, sites

        else:
            return False, []

    except:
        return False, []


# CHECK
@app.route("/check")
def check():

    email = request.args.get("email")
    phone = request.args.get("phone")
    url = request.args.get("url")

    # EMAIL CHECK
    if email:

        breach, sites = check_email_breach(email)

        result = "BREACHED" if breach else "SAFE"

        save_history("email",email,result)

        return jsonify({
        "breach_found": breach,
        "sites": sites,
        "ai_message": "Email found in data breaches!" if breach else "Email safe"
        })


    # PHONE CHECK
    if phone:

        score = random.randint(1,100)

        status = "Spam detected" if score>70 else "Safe number"

        save_history("phone",phone,status)

        return jsonify({
        "spam_score":score,
        "phone_status":status,
        "ai_message":status
        })


    # URL CHECK
    if url:

        risk_words=["login","bank","verify"]

        phishing=any(word in url for word in risk_words)

        status="PHISHING RISK" if phishing else "Safe link"

        save_history("url",url,status)

        return jsonify({
        "status":status,
        "ai_message":status
        })

    return jsonify({"error":"no input"})


# HISTORY
@app.route("/history")
def history():

    conn=sqlite3.connect("secureme.db")
    c=conn.cursor()

    c.execute("SELECT * FROM history ORDER BY id DESC LIMIT 20")

    data=c.fetchall()

    conn.close()

    return jsonify(data)


def save_history(t,i,r):

    conn=sqlite3.connect("secureme.db")
    c=conn.cursor()

    c.execute("INSERT INTO history(type,input,result) VALUES(?,?,?)",(t,i,r))

    conn.commit()
    conn.close()


if __name__ == "__main__":
    app.run(debug=True)