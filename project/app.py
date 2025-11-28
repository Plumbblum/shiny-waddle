import os
import json
from flask import Flask, render_template, request, jsonify, redirect, session

app = Flask(__name__)
app.secret_key = "super_secret_key"

BASE_DIR = os.path.dirname(os.path.abspath(__file__)) 
DATA_FILE = os.path.join(BASE_DIR, "stores.json")      


# --------------------------------------------------------
# Проверка авторизации
# --------------------------------------------------------
def login_required(func):
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect("/login")
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper
# --------------------------------------------------------

regions = [
    "Винницкая", "Волынская", "Днепропетровская", "Донецкая", "Житомирская",
    "Закарпатская", "Запорожская", "Ивано-Франковская", "Киевская", "Кировоградская",
    "Луганская", "Львовская", "Николаевская", "Одесская", "Полтавская",
    "Ровенская", "Сумская", "Тернопольская", "Харьковская", "Херсонская",
    "Хмельницкая", "Черкасская", "Черниговская", "Черновицкая"
]

def load_data():
    if not os.path.exists(DATA_FILE):
        return {}

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return {}
            return json.loads(content)
    except:
        return {}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# --------------------------------------------------------
# LOGIN PAGE
# --------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login = request.form.get("login")
        password = request.form.get("password")

        if login == "admin" and password == "admin":
            session["logged_in"] = True
            return redirect("/")

        return render_template("login.html", error="Неверный логин или пароль")

    return render_template("login.html")
# --------------------------------------------------------

@app.route("/")
@login_required
def index():
    return render_template("index.html", regions=regions)

@app.route("/region/<name>")
@login_required
def region_page(name):
    data = load_data()
    stores = data.get(name, [])
    return render_template("region.html", region=name, stores=stores)

@app.route("/save", methods=["POST"])
@login_required
def save():
    payload = request.json
    region = payload["region"]
    store = payload["store"]

    data = load_data()
    if region not in data:
        data[region] = []

    data[region].append(store)
    save_data(data)

    return jsonify({"status": "ok"})


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)
