import os
import socket
from functools import wraps

import psycopg2
from psycopg2.extras import RealDictCursor

from flask import (
    Flask, render_template, request,
    redirect, url_for, session,
    flash, jsonify, abort
)

from flask_wtf.csrf import CSRFProtect
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ["FLASK_SECRET_KEY"]
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("COOKIE_SECURE", "false").lower() == "true"
)

csrf = CSRFProtect(app)


# ==========================================
# POSTGRESQL ДЕРЕКТЕР БАЗАСЫ
# ==========================================

def get_db():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db_primary"),
        port=5432,
        database=os.getenv("POSTGRES_DB", "internstudent"),
        user=os.getenv("POSTGRES_USER", "internadmin"),
        password=os.environ["POSTGRES_PASSWORD"],
        cursor_factory=RealDictCursor,
        connect_timeout=5
    )


def query(sql, params=(), fetch=None):
    conn = get_db()

    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)

                if fetch == "one":
                    return cur.fetchone()

                if fetch == "all":
                    return cur.fetchall()

    finally:
        conn.close()


# ==========================================
# ADMIN АККАУНТЫН ЖАСАУ
# ==========================================

def create_admin():
    email = os.environ["ADMIN_EMAIL"].lower()
    password = os.environ["ADMIN_PASSWORD"]

    query(
        """
        INSERT INTO users
        (full_name, email, password_hash, role)
        VALUES (%s, %s, %s, 'admin')
        ON CONFLICT (email) DO NOTHING
        """,
        (
            "internStudent Admin",
            email,
            generate_password_hash(password)
        )
    )


# ==========================================
# РӨЛДЕРДІ ТЕКСЕРУ
# ==========================================

def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Алдымен жүйеге кіріңіз.", "warning")
            return redirect(url_for("login"))

        return func(*args, **kwargs)

    return wrapper


def role_required(role):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):

            if not session.get("user_id"):
                return redirect(url_for("login"))

            if session.get("role") != role:
                abort(403)

            return func(*args, **kwargs)

        return wrapper

    return decorator


# ==========================================
# БАСТЫ БЕТ
# ==========================================

@app.route("/")
def index():
    internships = query(
        """
        SELECT * FROM internships
        ORDER BY created_at DESC
        LIMIT 6
        """,
        fetch="all"
    )

    stats = query(
        """
        SELECT
        (SELECT COUNT(*) FROM internships) AS internships,
        (SELECT COUNT(*) FROM users
         WHERE role = 'student') AS students,
        (SELECT COUNT(*) FROM applications) AS applications
        """,
        fetch="one"
    )

    return render_template(
        "index.html",
        internships=internships,
        stats=stats
    )


# ==========================================
# ТІРКЕЛУ
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form.get(
            "full_name", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")
        role = request.form.get("role", "student")

        if role not in ("student", "employer"):
            abort(400)

        if not full_name or not email or len(password) < 8:
            flash(
                "Барлық өрісті толтырыңыз. Пароль кемінде 8 таңба.",
                "danger"
            )
            return redirect(url_for("register"))

        existing = query(
            "SELECT id FROM users WHERE email = %s",
            (email,),
            fetch="one"
        )

        if existing:
            flash("Бұл email тіркелген.", "danger")
            return redirect(url_for("register"))

        try:
            query(
                """
                INSERT INTO users
                (full_name, email, password_hash, role)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    full_name,
                    email,
                    generate_password_hash(password),
                    role
                )
            )
        except psycopg2.errors.UniqueViolation:
            flash("Бұл email тіркелген.", "danger")
            return redirect(url_for("register"))

        flash("Тіркелу сәтті аяқталды!", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


# ==========================================
# ЖҮЙЕГЕ КІРУ
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")

        user = query(
            "SELECT * FROM users WHERE email = %s",
            (email,),
            fetch="one"
        )

        if user and check_password_hash(
            user["password_hash"], password
        ):

            session.clear()

            session["user_id"] = user["id"]
            session["full_name"] = user["full_name"]
            session["role"] = user["role"]

            flash("Қош келдіңіз!", "success")

            if user["role"] == "admin":
                return redirect(url_for("admin_project"))

            if user["role"] == "employer":
                return redirect(url_for("employer"))

            return redirect(url_for("profile"))

        flash("Email немесе пароль қате.", "danger")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("index"))


# ==========================================
# ТАҒЫЛЫМДАМАЛАР ЖӘНЕ ІЗДЕУ
# ==========================================

@app.route("/internships")
@app.route("/product")
def product():

    search = request.args.get("search", "").strip()
    city = request.args.get("city", "").strip()
    category = request.args.get("category", "").strip()
    work_format = request.args.get("work_format", "").strip()

    sql = "SELECT * FROM internships WHERE 1=1"
    params = []

    if search:
        sql += """
            AND (title ILIKE %s OR company ILIKE %s)
        """
        params.extend([
            f"%{search}%",
            f"%{search}%"
        ])

    if city:
        sql += " AND city = %s"
        params.append(city)

    if category:
        sql += " AND category = %s"
        params.append(category)

    if work_format:
        sql += " AND work_format = %s"
        params.append(work_format)

    sql += " ORDER BY created_at DESC"

    internships = query(
        sql,
        tuple(params),
        fetch="all"
    )

    return render_template(
        "product.html",
        internships=internships
    )


# ==========================================
# ТАҒЫЛЫМДАМАҒА ӨТІНІМ БЕРУ
# ==========================================

@app.route("/apply/<int:internship_id>", methods=["POST"])
@role_required("student")
def apply(internship_id):

    internship = query(
        "SELECT id FROM internships WHERE id = %s",
        (internship_id,),
        fetch="one"
    )

    if not internship:
        abort(404)

    result = query(
        """
        INSERT INTO applications
        (user_id, internship_id)
        VALUES (%s, %s)
        ON CONFLICT (user_id, internship_id)
        DO NOTHING
        RETURNING id
        """,
        (session["user_id"], internship_id),
        fetch="one"
    )

    if result:
        flash("Өтінім сәтті жіберілді!", "success")
    else:
        flash("Сіз бұл орынға өтінім бергенсіз.", "warning")

    return redirect(url_for("profile"))


# ==========================================
# СТУДЕНТТІҢ ЖЕКЕ КАБИНЕТІ
# ==========================================

@app.route("/profile")
@login_required
def profile():

    user = query(
        """
        SELECT id, full_name, email, role, created_at
        FROM users WHERE id = %s
        """,
        (session["user_id"],),
        fetch="one"
    )

    if not user:
        session.clear()
        return redirect(url_for("login"))

    applications = query(
        """
        SELECT
            a.id,
            a.status,
            a.created_at,
            i.title,
            i.company,
            i.city,
            i.salary
        FROM applications a
        JOIN internships i
        ON a.internship_id = i.id
        WHERE a.user_id = %s
        ORDER BY a.created_at DESC
        """,
        (session["user_id"],),
        fetch="all"
    )

    return render_template(
        "profile.html",
        user=user,
        applications=applications
    )


# ==========================================
# ЖҰМЫС БЕРУШІ КАБИНЕТІ
# ==========================================

@app.route("/employer", methods=["GET", "POST"])
@role_required("employer")
def employer():

    if request.method == "POST":

        fields = [
            "title", "company", "city",
            "category", "work_format",
            "salary", "description", "requirements"
        ]

        values = [
            request.form.get(field, "").strip()
            for field in fields
        ]

        required_indexes = [0, 1, 2, 3, 4, 6]

        if not all(values[i] for i in required_indexes):
            flash("Міндетті өрістерді толтырыңыз.", "danger")
            return redirect(url_for("employer"))

        query(
            """
            INSERT INTO internships (
                title, company, city, category,
                work_format, salary, description,
                requirements, employer_id
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            tuple(values) + (session["user_id"],)
        )

        flash("Тағылымдама жарияланды!", "success")
        return redirect(url_for("employer"))

    internships = query(
        """
        SELECT * FROM internships
        WHERE employer_id = %s
        ORDER BY created_at DESC
        """,
        (session["user_id"],),
        fetch="all"
    )

    applications = query(
        """
        SELECT a.id, a.status, u.full_name,
               i.title, a.created_at
        FROM applications a
        JOIN users u ON a.user_id = u.id
        JOIN internships i ON a.internship_id = i.id
        WHERE i.employer_id = %s
        ORDER BY a.created_at DESC
        """,
        (session["user_id"],),
        fetch="all"
    )

    return render_template(
        "employer.html",
        internships=internships,
        applications=applications
    )


# ==========================================
# ADMIN — ЖОБА ПАСПОРТЫ
# ==========================================

@app.route("/admin/project", methods=["GET", "POST"])
@role_required("admin")
def admin_project():

    if request.method == "POST":

        try:
            tam = int(request.form.get("tam", 0))
            sam = int(request.form.get("sam", 0))
            som = int(request.form.get("som", 0))

            if not 0 <= som <= sam <= tam:
                raise ValueError

        except ValueError:
            flash("TAM ≥ SAM ≥ SOM ≥ 0 болуы керек.", "danger")
            return redirect(url_for("admin_project"))

        query(
            """
            UPDATE project_profile SET
                project_name = %s,
                slogan = %s,
                problem_solution = %s,
                target_audience = %s,
                market_analysis = %s,
                competitors = %s,
                tam = %s,
                sam = %s,
                som = %s,
                market_source = %s,
                mvp_conclusion = %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = 1
            """,
            (
                request.form.get("project_name"),
                request.form.get("slogan"),
                request.form.get("problem_solution"),
                request.form.get("target_audience"),
                request.form.get("market_analysis"),
                request.form.get("competitors"),
                tam, sam, som,
                request.form.get("market_source"),
                request.form.get("mvp_conclusion")
            )
        )

        flash("Жоба паспорты сақталды!", "success")
        return redirect(url_for("admin_project"))

    project = query(
        "SELECT * FROM project_profile WHERE id = 1",
        fetch="one"
    )

    surveys = query(
        "SELECT * FROM surveys ORDER BY created_at DESC",
        fetch="all"
    )

    return render_template(
        "admin_project.html",
        project=project,
        surveys=surveys
    )


# ==========================================
# ЖОБА ТУРАЛЫ
# ==========================================

@app.route("/about")
def about():

    project = query(
        "SELECT * FROM project_profile WHERE id = 1",
        fetch="one"
    )

    return render_template(
        "about.html",
        project=project
    )


# ==========================================
# САУАЛНАМА
# ==========================================

@app.route("/survey", methods=["GET", "POST"])
def survey():

    if request.method == "POST":

        query(
            """
            INSERT INTO surveys (
                full_name, university, specialty,
                experience, difficulty, suggestion
            )
            VALUES (%s,%s,%s,%s,%s,%s)
            """,
            (
                request.form.get("full_name"),
                request.form.get("university"),
                request.form.get("specialty"),
                request.form.get("experience"),
                request.form.get("difficulty"),
                request.form.get("suggestion")
            )
        )

        flash("Сауалнама қабылданды!", "success")
        return redirect(url_for("survey"))

    return render_template("survey.html")


# ==========================================
# БАЙЛАНЫС
# ==========================================

@app.route("/contact", methods=["GET", "POST"])
def contact():

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        if not all([full_name, email, message]):
            flash("Барлық өрісті толтырыңыз.", "danger")
            return redirect(url_for("contact"))

        query(
            """
            INSERT INTO messages
            (full_name, email, message)
            VALUES (%s,%s,%s)
            """,
            (full_name, email, message)
        )

        flash("Хабарлама жіберілді!", "success")
        return redirect(url_for("contact"))

    return render_template(
        "contact.html",
        github_url=os.getenv("GITHUB_URL", "")
    )


# ==========================================
# HEALTH CHECK
# ==========================================

@app.route("/health")
def health():

    try:
        query("SELECT 1", fetch="one")

        return jsonify({
            "status": "healthy",
            "project": "internStudent",
            "database": "connected",
            "container": socket.gethostname()
        }), 200

    except psycopg2.Error:

        return jsonify({
            "status": "unhealthy",
            "database": "disconnected"
        }), 503


# ==========================================
# ADMIN ҚОЛЖЕТІМДІЛІГІ
# ==========================================

@app.errorhandler(403)
def forbidden(error):
    return "403 — Бұл бөлімге кіруге рұқсатыңыз жоқ.", 403


@app.errorhandler(404)
def not_found(error):
    return "404 — Бет табылмады.", 404


# ==========================================
# ADMIN ИНИЦИАЛИЗАЦИЯСЫ
# ==========================================

@app.cli.command("init-admin")
def init_admin_command():
    create_admin()
    print("Admin аккаунты дайын.")


# ==========================================
# СЕРВЕРДІ ІСКЕ ҚОСУ
# ==========================================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )