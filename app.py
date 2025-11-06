from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_bcrypt import Bcrypt
import sqlite3
import requests

app = Flask(__name__)
app.secret_key = "super_secret_key"
bcrypt = Bcrypt(app)

WEBHOOK_URL = "https://discord.com/api/webhooks/1436043161901469847/HWRtQ1JCzCtFHkI_D9yem7tW7LIW1KPzhm6CXdvaNR4GnP20hLGIZDrYj4Q759yD6Fk5"

# 🧱 Tworzenie tabeli, jeśli nie istnieje
def init_db():
    with sqlite3.connect("database.db") as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            );
        """)
        conn.commit()

init_db()

# 🔐 Strona rejestracji
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        first_name = request.form["first_name"].strip()
        last_name = request.form["last_name"].strip()
        email = request.form["email"].strip()
        password = bcrypt.generate_password_hash(request.form["password"]).decode("utf-8")

        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO users (first_name, last_name, email, password) VALUES (?, ?, ?, ?)",
                               (first_name, last_name, email, password))
                conn.commit()
                flash("Rejestracja udana! Możesz się zalogować.", "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("Ten email jest już zarejestrowany.", "error")
    return render_template("register.html")

# 🔑 Strona logowania
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"].strip()

        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            user = cursor.fetchone()

            if user and bcrypt.check_password_hash(user[4], password):
                session["user_id"] = user[0]
                session["user_name"] = user[1]
                flash(f"Witaj, {user[1]}!", "success")
                return redirect(url_for("dashboard"))
            else:
                flash("Nieprawidłowy email lub hasło.", "error")

    return render_template("login.html")

# 📋 Panel po zalogowaniu
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        imie = request.form["first_name"]
        nazwisko = request.form["last_name"]
        email = request.form["email"]
        opis = request.form["description"]

        data = {
            "username": "Nowe zgłoszenie 📨",
            "embeds": [{
                "title": "Nowe zamówienie strony internetowej",
                "color": 3447003,
                "fields": [
                    {"name": "Imię", "value": imie},
                    {"name": "Nazwisko", "value": nazwisko},
                    {"name": "Email", "value": email},
                    {"name": "Opis strony", "value": opis}
                ]
            }]
        }

        try:
            requests.post(WEBHOOK_URL, json=data)
            flash("✅ Zgłoszenie zostało wysłane!", "success")
        except:
            flash("❌ Błąd przy wysyłaniu webhooka.", "error")

    return render_template("dashboard.html")

# 🚪 Wylogowanie
@app.route("/logout")
def logout():
    session.clear()
    flash("Zostałeś wylogowany.", "info")
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
