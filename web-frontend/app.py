from flask import Flask, flash, render_template, request, session, redirect, url_for, jsonify
import sqlite3, os
import requests
import json

app = Flask(__name__)

# TODO Randomly generate a secure key
app.secret_key = "This_key_is_unsafe_to_use_in_production!"

# Create the datebase for users
if os.path.exists("users.db"):
    os.remove("users.db")

print("Creating fresh db for the users...")
conn = sqlite3.connect("users.db")
c = conn.cursor()

c.execute(
    """
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        password TEXT NOT NULL
    )
"""
)

conn.commit()
conn.close()
print("Database has been created.")
print()


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return render_template("login.html")

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = sqlite3.connect("users.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = "SELECT * FROM users WHERE username = ? AND password = ?"

        try:
            cursor.execute(query, (username, password))
            user = cursor.fetchone()
            if user:
                session["user"] = user["username"]
                flash("Logged in successfully!", "success")
                return redirect(url_for("home"))
            else:
                flash(f"Login failed for user {username}", "error")
                return redirect(url_for("login"))
        except Exception as e:
            flash(f"Login failed for user {username}", "error")
            return redirect(url_for("login"))
        finally:
            conn.close()


@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "GET":
        return render_template("signup.html")

    # TODO template needs to conmfirm correct password! And needs to send encrypted password!
    # TODO check password and username requirements both server and client side!
    # TODO add password hashes!

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if not username or not password:
            flash("Username and password are required", "error")
            return render_template("signup.html")

        conn = sqlite3.connect("users.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password),
            )
            conn.commit()
            flash("Account successfully created! Please login.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            conn.close()
            flash("Username already exists.", "error")
            return render_template("signup.html")
        finally:
            conn.close()


@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("You have been logged out.", "success")
    return render_template("home.html")


@app.route("/practice")
def practice():

    # TODO we need to automatically pull a list of challenges from files in this repo

    challenges = [
        {
            "name": "web-mutate",
            "tagline": "Beginner-friendly Web exploit practice",
            "description": "This challenge is slightly different everytime you attempt it...",
            "image_url": "https://bulma.io/assets/images/placeholders/1280x960.png",
            "icon_url": "https://bulma.io/assets/images/placeholders/96x96.png",
        },
        {
            "name": "juice-shop",
            "tagline": "The OG web CTF challenge",
            "description": "Probably the most modern and sophisticated insecure web application",
            "image_url": "https://bulma.io/assets/images/placeholders/1280x960.png",
            "icon_url": "https://bulma.io/assets/images/placeholders/96x96.png",
        },
    ]

    return render_template("practice.html", challenges=challenges)


@app.route("/learn")
def learn():

    modules = [
        {
            "id": 1,
            "title": "SQL Injection",
            "description": "Understand the fundamentals of SQL Injection, how it works, and how to exploit it safely.",
            "url": "sqli",
        },
        {
            "id": 2,
            "title": "Cross-Site Scripting (XSS)",
            "description": "Learn about reflected, stored, and DOM-based XSS and the techniques attackers use to exploit them.",
            "url": "xss",
        },
        {
            "id": 3,
            "title": "Command Injection",
            "description": "Explore how unsanitized user input can lead to OS command execution vulnerabilities.",
            "url": "cmdi",
        },
        {
            "id": 4,
            "title": "File Upload Vulnerabilities",
            "description": "Dive into common mistakes in file upload handling and how they lead to arbitrary code execution.",
            "url": "ufu",
        },
        {
            "id": 5,
            "title": "Insecure Direct Object Reference",
            "description": "Study how insecure direct object reference lets you access unauthorised data .",
            "url": "idor",
        },
    ]

    return render_template("learn.html", modules=modules)


@app.route("/learn/<module>")
def learn_module(module):

    try:
        return render_template(f"learning-modules/{module}.html")
    except:
        flash("Unable to find learning module...", "error")
        return redirect(url_for("learn"))


@app.route("/start-challenge")
def start_challenge():
    # we are bing passed a challenge name that can be used to select contianer to run
    # challenge = request.args.get('id')
    
    # TODO check if user already has challenge started! They can only have one challenge.

    if not session.get("user"):
        flash("You must be signed in to start a challenge.", "error")
        return redirect(url_for("login"))

    challenge_name = request.args.get('id')

    response = requests.post(
    'http://challenge-api.challenge.svc.cluster.local/create-challenge',
    json={"challenge": challenge_name}
    )
    challenge_url_token = response.json()['challenge-name']

    return redirect(url_for('loading', url=f'http://ctf.local/{challenge_url_token}/vnc.html'))


@app.route("/loading")
def loading():
    url = request.args.get('url')
    return render_template('loading.html', target_url=url)

@app.route("/admin-dashboard", methods=["GET"])
def admin_dashboard():
    user = session.get("user")

    if user != "admin":
        flash("Only admins can access the admin dashboard :(", "error")
        return render_template("home.html")

    response = requests.get('http://challenge-api.challenge.svc.cluster.local/list-challenges')
    challenges = response.json()
    return render_template("admin-dashboard.html", challenges=challenges)

@app.route("/delete-challenge", methods=["POST"])
def delete_challenge():
    user = session.get("user")
    if user != "admin":
        flash("You are not authorised to delete challenge containers...", "error")
        return render_template("home.html")

    challenge_name = request.form.get("release_name")
    if not challenge_name:
        return "Missing 'release_name' in JSON payload.", 400

    response = requests.post(
    "http://challenge-api.challenge.svc.cluster.local/delete-challenge",
    json={"release_name": challenge_name}
    )
    flash("Challenge has been deleted.", "success")
    return redirect(url_for("admin_dashboard"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
