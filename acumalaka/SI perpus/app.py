from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

def get_db():
    return sqlite3.connect("database.db")

# ================= INIT DB =================
def init_db():
    db = get_db()
    c = db.cursor()

    # users
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        role TEXT
    )''')

    # books
    c.execute('''CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY,
        title TEXT,
        publisher TEXT,
        category TEXT,
        image TEXT
    )''')

    # pinjam (per user)
    c.execute('''CREATE TABLE IF NOT EXISTS pinjam (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        book_id INTEGER
    )''')

    # isi 15 buku

    books = [
    (1, "Asuhan Gizi Nutritional Care Process", "Anggreani Adisty Cynthia", "Gizi", "buku1.jpg"),
    (2, "At A Glance Ilmu Gizi", "Barasi E. Mary", "Gizi", "buku2.jpg"),
    (3, "Berbagai Cara Pendidikan Gizi", "Suhardjo", "Gizi", "buku3.jpg"),
    (4, "Analisis Wacana Sebuah Kajian Bahasa", "Rani Abdul", "Bahasa", "buku4.jpg"),
    (5, "Antonimi dalam Bahasa Jawa", "Sukardi", "Bahasa", "buku5.jpg"),
    (6, "Bahasa Bagongan", "Poedjosoedarmo Soepomo", "Bahasa", "buku6.jpg"),
    (7, "Bahasa Indonesia dalam Masyarakat; Telaah Semantik", "Chaer Abdul", "Bahasa", "buku7.jpg"),
    (8, "Antropologi Biologis", "Jacop", "Antropologi", "buku8.jpg"),
    (9, "Antropologi dan Pembangunan Indonesia", "Marzali Amri", "Antropologi", "buku9.jpg"),
    (10, "Antropologi Dental", "Artaria Myrtati Dyah", "Antropologi", "buku10.jpg"),
    (11, "Antropologi Forensik", "Indriati Etty", "Antropologi", "buku11.jpg"),
    (12, "Aplikasi Matematika Analitis untuk Bidang Teknik", "Murachman Bardi", "Matematika", "buku12.jpg"),
    (13, "Aplikasi MATLAB untuk Matematika Teknik", "Laksono Heru Dibyo", "Matematika", "buku13.jpg"),
    (14, "Asas-Asas Matematika Fisika dan Teknik", "Soedojo Peter", "Matematika", "buku14.jpg"),
    (15, "Filsafat Matematika", "Haryono Didi", "Matematika", "buku.jpg")
    ]

    c.execute("SELECT COUNT(*) FROM books")
    if c.fetchone()[0] == 0:
        c.executemany("INSERT INTO books VALUES (?,?,?,?,?)", books)

    # admin default
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users(username,password,role) VALUES ('megumi','jujutsukaisen','admin')")

    db.commit()
    db.close()

init_db()

# ================= ROUTES =================

@app.route("/")
def home():
    return redirect("/login")

# REGISTER
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        db = get_db()
        db.execute("INSERT INTO users(username,password,role) VALUES (?,?,?)",
                   (request.form["username"], request.form["password"], "user"))
        db.commit()
        return redirect("/login")
    return render_template("register.html")

# LOGIN
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (request.form["username"], request.form["password"])
        ).fetchone()

        if user:
            session["user"] = user[1]
            session["role"] = user[3]

            if user[3] == "admin":
                return redirect("/admin")
            return redirect("/user")

    return render_template("login.html")

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# USER PAGE
@app.route("/user")
def user():
    if "role" not in session:
        return redirect("/login")

    db = get_db()

    keyword = request.args.get("search", "")
    kategori = request.args.get("kategori", "")

    query = "SELECT * FROM books WHERE 1=1"

    if keyword:
        query += f" AND title LIKE '%{keyword}%'"
    if kategori:
        query += f" AND category='{kategori}'"

    books = db.execute(query).fetchall()

    # buku yang dipinjam user
    dipinjam = db.execute(
        "SELECT book_id FROM pinjam WHERE user=?",
        (session["user"],)
    ).fetchall()

    dipinjam_ids = [d[0] for d in dipinjam]

    return render_template("user.html",
                           books=books,
                           dipinjam_ids=dipinjam_ids)

# ADMIN PAGE
@app.route("/admin")
def admin():
    if session.get("role") != "admin":
        return redirect("/login")

    db = get_db()
    books = db.execute("SELECT * FROM books").fetchall()
    return render_template("admin.html", books=books)

# PINJAM
@app.route("/pinjam/<int:id>")
def pinjam(id):
    db = get_db()
    db.execute("INSERT INTO pinjam(user,book_id) VALUES (?,?)",
               (session["user"], id))
    db.commit()
    return redirect("/user")

# KEMBALI
@app.route("/kembali/<int:id>")
def kembali(id):
    db = get_db()
    db.execute("DELETE FROM pinjam WHERE user=? AND book_id=?",
               (session["user"], id))
    db.commit()
    return redirect("/user")

# TAMBAH (ADMIN)
@app.route("/tambah", methods=["POST"])
def tambah():
    if session.get("role") != "admin":
        return redirect("/login")

    db = get_db()
    db.execute("INSERT INTO books VALUES (?,?,?,?,?)",
               (request.form["id"], request.form["title"],
                request.form["publisher"], request.form["category"],
                request.form["image"]))
    db.commit()
    return redirect("/admin")

# HAPUS (ADMIN)
@app.route("/hapus/<int:id>")
def hapus(id):
    if session.get("role") != "admin":
        return redirect("/login")

    db = get_db()
    db.execute("DELETE FROM books WHERE id=?", (id,))
    db.commit()
    return redirect("/admin")

app.run(debug=True)