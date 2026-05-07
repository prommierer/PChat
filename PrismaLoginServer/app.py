from flask import Flask, render_template, request, redirect
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer
import sqlite3
import hashlib
import config

app = Flask(__name__)

app.secret_key = config.SECRET_KEY

app.config["MAIL_SERVER"] = config.MAIL_SERVER
app.config["MAIL_PORT"] = config.MAIL_PORT
app.config["MAIL_USE_TLS"] = config.MAIL_USE_TLS
app.config["MAIL_USERNAME"] = config.MAIL_USERNAME
app.config["MAIL_PASSWORD"] = config.MAIL_PASSWORD

mail = Mail(app)

serializer = URLSafeTimedSerializer(app.secret_key)

def db():
    return sqlite3.connect("users.db")

def hash_pw(p):
    return hashlib.sha256(p.encode()).hexdigest()

@app.route("/")
def home():
    return redirect("/login")

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = hash_pw(request.form["password"])

        database = db()
        cursor = database.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=? AND verified=1",
            (email,password)
        )

        user = cursor.fetchone()

        if user:

            token = serializer.dumps(email, salt="login")

            return redirect(
                f"https://prismachat.onrender.com/login_success?token={token}"
            )

    return render_template("login.html")

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        email = request.form["email"]
        password = hash_pw(request.form["password"])

        database = db()
        cursor = database.cursor()

        cursor.execute(
            "INSERT INTO users(email,password,verified) VALUES(?,?,0)",
            (email,password)
        )

        database.commit()

        token = serializer.dumps(email, salt="verify")

        link = f"https://loginpchat.onrender.com/verify/{token}"

        msg = Message(
            "Prisma Bestätigung",
            sender=config.MAIL_USERNAME,
            recipients=[email]
        )

        msg.body = f"Bestätige deinen Account:\n{link}"

        mail.send(msg)

        return render_template("success.html")

    return render_template("register.html")

@app.route("/verify/<token>")
def verify(token):

    email = serializer.loads(
        token,
        salt="verify",
        max_age=3600
    )

    database = db()
    cursor = database.cursor()

    cursor.execute(
        "UPDATE users SET verified=1 WHERE email=?",
        (email,)
    )

    database.commit()

    return redirect("/login")

app.run()