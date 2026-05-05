from flask import Flask, render_template, request, redirect, session
import sqlite3, random

app = Flask(__name__)
app.secret_key = "secret123"

def get_db():
    return sqlite3.connect("database.db")

@app.route("/")
def home():
    return redirect("/login")

# SIGNUP
@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        acc_no = random.randint(100000,999999)

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (name,email,password,account_no) VALUES (?,?,?,?)",
                (name,email,password,acc_no)
            )
            db.commit()
        except:
            return "Email already exists!"

        return redirect("/login")

    return render_template("signup.html")

# LOGIN
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email,password)
        ).fetchone()

        if user:
            session["user"] = user[0]

            if email == "admin@gmail.com":
                session["admin"] = True
            else:
                session["admin"] = False

            return redirect("/dashboard")

    return render_template("login.html")

# DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE id=?",
        (session["user"],)
    ).fetchone()

    return render_template("dashboard.html", user=user)

# DEPOSIT
@app.route("/deposit", methods=["POST"])
def deposit():
    amount = int(request.form["amount"])

    db = get_db()
    db.execute(
        "UPDATE users SET balance = balance + ? WHERE id=?",
        (amount, session["user"])
    )

    db.execute(
        "INSERT INTO transactions (user_id,type,amount) VALUES (?,?,?)",
        (session["user"], "Deposit", amount)
    )

    db.commit()

    return render_template("message.html", msg=f"You deposited {amount} Rs")

# WITHDRAW
@app.route("/withdraw", methods=["POST"])
def withdraw():
    amount = int(request.form["amount"])

    db = get_db()
    db.execute(
        "UPDATE users SET balance = balance - ? WHERE id=?",
        (amount, session["user"])
    )

    db.execute(
        "INSERT INTO transactions (user_id,type,amount) VALUES (?,?,?)",
        (session["user"], "Withdraw", amount)
    )

    db.commit()

    return render_template("message.html", msg=f"You withdrew {amount} Rs")

# TRANSFER
@app.route("/transfer", methods=["GET","POST"])
def transfer():
    if request.method == "POST":
        bank = request.form["bank"]
        account = request.form["account"]
        amount = int(request.form["amount"])

        # VALIDATION
        if not account.isdigit() or len(account) != 5:
            return render_template("message.html", msg="Account must be 5 digits ❌")

        db = get_db()

        user = db.execute(
            "SELECT balance FROM users WHERE id=?",
            (session["user"],)
        ).fetchone()

        if user[0] < amount:
            return render_template("message.html", msg="Not enough balance ❌")

        db.execute(
            "UPDATE users SET balance = balance - ? WHERE id=?",
            (amount, session["user"])
        )

        db.execute(
            "INSERT INTO transactions (user_id,type,amount) VALUES (?,?,?)",
            (session["user"], f"Transfer to {bank} ({account})", amount)
        )

        db.commit()

        return render_template("message.html", msg=f"Sent {amount} Rs to {bank}")

    return render_template("transfer.html")

# 🔥 ADMIN PANEL
@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect("/login")
    return render_template("admin.html")

# 🔥 FIXED SUMMARY (optional safe)
@app.route("/admin_summary")
def admin_summary():
    if not session.get("admin"):
        return redirect("/login")

    db = get_db()
    users = db.execute("SELECT * FROM users").fetchall()

    total = len(users)
    money = sum([u[4] for u in users]) if users else 0

    return render_template("admin_summary.html", total=total, money=money)

# ACCOUNTS
@app.route("/admin_accounts")
def admin_accounts():
    if not session.get("admin"):
        return redirect("/login")

    db = get_db()
    users = db.execute("SELECT * FROM users").fetchall()

    return render_template("admin_accounts.html", users=users)

# 🔥 FIXED TRANSACTIONS (JOIN)
@app.route("/admin_transactions")
def admin_transactions():
    if not session.get("admin"):
        return redirect("/login")

    db = get_db()

    data = db.execute("""
        SELECT users.name, transactions.type, transactions.amount
        FROM transactions
        JOIN users ON transactions.user_id = users.id
    """).fetchall()

    return render_template("admin_transactions.html", data=data)

# FEEDBACK
@app.route("/admin_feedback")
def admin_feedback():
    if not session.get("admin"):
        return redirect("/login")

    db = get_db()
    data = db.execute("SELECT * FROM feedback").fetchall()

    return render_template("admin_feedback.html", data=data)

# CONTACT
@app.route("/contact", methods=["GET","POST"])
def contact():
    if request.method == "POST":
        email = request.form["email"]
        message = request.form["message"]

        db = get_db()
        db.execute(
            "INSERT INTO feedback (email,message) VALUES (?,?)",
            (email,message)
        )
        db.commit()

        return render_template("message.html", msg="Thanks for your feedback ❤️")

    return render_template("contact.html")

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)