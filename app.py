from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "event_secret_key"

def get_db():
    conn = sqlite3.connect("events.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():

    conn = sqlite3.connect("events.db")

    conn.execute("""
    CREATE TABLE IF NOT EXISTS admin(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS events(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        description TEXT,
        image TEXT,
        price INTEGER
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS bookings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        mobile TEXT,
        address TEXT,
        event TEXT,
        date TEXT,
        guests INTEGER
    )
    """)

    # Insert default events if empty
    cur = conn.execute("SELECT COUNT(*) FROM events")
    if cur.fetchone()[0] == 0:
        conn.executemany("""
        INSERT INTO events(name,description,image,price)
        VALUES (?,?,?,?)
        """, [
            ("Birthday Event", "Beautiful birthday setup",
             "https://images.unsplash.com/photo-1464349153735-7db50ed83c84", 5000),

            ("Anniversary Event", "Romantic celebration setup",
             "https://images.unsplash.com/photo-1519741497674-611481863552", 8000),

            ("Proposal Event", "Special proposal decorations",
             "https://images.unsplash.com/photo-1518199266791-5375a83190b7", 10000)
        ])

    conn.commit()
    conn.close()


create_tables()

def is_admin_logged_in():
    return "admin" in session

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/events")
def events():
    conn = get_db()
    events = conn.execute("SELECT * FROM events").fetchall()
    conn.close()
    return render_template("events.html", events=events)

@app.route("/booking/<int:event_id>")
def booking(event_id):

    conn = get_db()
    event = conn.execute(
        "SELECT * FROM events WHERE id=?",
        (event_id,)
    ).fetchone()
    conn.close()

    if not event:
        return "Event not found"

    return render_template("booking.html", event=event)

@app.route("/confirm", methods=["POST"])
def confirm():

    name = request.form.get("name")
    mobile = request.form.get("mobile")
    address = request.form.get("address")
    date = request.form.get("date")
    guests = request.form.get("guests")
    event = request.form.get("event")

    
    if not (name and mobile and address and date and event):
        return "All fields are required"

    conn = get_db()

    conn.execute("""
        INSERT INTO bookings(name, mobile, address, event, date, guests)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, mobile, address, event, date, guests))

    conn.commit()
    conn.close()

    return render_template("confirmation.html")

@app.route("/admin_register", methods=["GET", "POST"])
def admin_register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        # Validation
        if not username or not password:
            flash("Username and password cannot be empty", "error")
            return render_template("admin_register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters long", "error")
            return render_template("admin_register.html")

        hashed_password = generate_password_hash(password)

        conn = get_db()

        try:
            conn.execute(
                "INSERT INTO admin(username,password) VALUES (?,?)",
                (username, hashed_password)
            )
            conn.commit()
            conn.close()
            flash("Registration successful! Please login.", "success")
            return redirect("/admin_login")
        except sqlite3.IntegrityError:
            conn.close()
            flash("Username already exists. Please choose a different username.", "error")
            return render_template("admin_register.html")
        except Exception as e:
            conn.close()
            flash(f"An error occurred: {str(e)}", "error")
            return render_template("admin_register.html")

    return render_template("admin_register.html")


@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Username and password are required", "error")
            return render_template("admin_login.html")

        conn = get_db()

        admin = conn.execute(
            "SELECT * FROM admin WHERE username=?",
            (username,)
        ).fetchone()

        conn.close()

        if admin and check_password_hash(admin["password"], password):
            session["admin"] = username
            return redirect("/admin")

        flash("Invalid username or password", "error")
        return render_template("admin_login.html")

    return render_template("admin_login.html")

@app.route("/admin")
def admin():

    if not is_admin_logged_in():
        return redirect("/admin_login")

    conn = get_db()
    events = conn.execute("SELECT * FROM events").fetchall()
    conn.close()

    return render_template("admin.html", events=events)

@app.route("/add_event", methods=["POST"])
def add_event():

    if not is_admin_logged_in():
        return redirect("/admin_login")

    name = request.form.get("name")
    description = request.form.get("description")
    image = request.form.get("image")
    price = request.form.get("price")

    conn = get_db()

    conn.execute(
        "INSERT INTO events(name,description,image,price) VALUES (?,?,?,?)",
        (name, description, image, price)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")

@app.route("/delete_event/<int:id>")
def delete_event(id):

    if not is_admin_logged_in():
        return redirect("/admin_login")

    conn = get_db()
    conn.execute("DELETE FROM events WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/admin")

@app.route("/view_booking/<event_name>")
def view_booking(event_name):

    if not is_admin_logged_in():
        return redirect("/admin_login")

    conn = get_db()

    bookings = conn.execute(
        "SELECT * FROM bookings WHERE event=?",
        (event_name,)
    ).fetchall()

    conn.close()

    return render_template(
        "view_booking.html",
        bookings=bookings,
        event_name=event_name
    )

@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)