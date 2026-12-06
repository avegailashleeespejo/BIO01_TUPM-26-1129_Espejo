import os
from pathlib import Path
from flask import Flask, app, render_template, redirect, url_for, flash, abort, send_file, request
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from flask_wtf.csrf import CSRFError, CSRFProtect
from config import Config
from extensions import db
from models import User
from forms import RegistrationForm, LoginForm
from analysis.pipeline import run_pipeline, AnalysisError

BASE_DIR = Path(__file__).resolve().parent

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)

    csrf = CSRFProtect(app)

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    with app.app_context():
        db.create_all()

    @app.route("/")
    def home():
        return render_template("home.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        form = RegistrationForm()
        if form.validate_on_submit():
            user = User(email=form.email.data.strip().lower())
            user.set_password(form.password.data)
            db.session.add(user)
            try:
                db.session.commit()
                flash("Your account was created. You can now sign in.", "success")
                return redirect(url_for("login"))
            except Exception:
                db.session.rollback()
                flash("That email may already be registered. Please try another.", "danger")
        return render_template("register.html", form=form)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data.strip().lower()).first()
            if user and user.check_password(form.password.data):
                login_user(user)
                flash("Welcome back.", "success")
                return redirect(url_for("dashboard"))
            flash("Invalid email or password.", "danger")
        return render_template("login.html", form=form)

    @app.route("/logout", methods=["GET", "POST"])
    @login_required
    def logout():
        if request_method_is_post():
            logout_user()
            return render_template("logout.html")
        # Logout is intentionally performed only through the CSRF-protected POST form.
        return render_template("logout_confirm.html")

    @app.route("/dashboard")
    @login_required
    def dashboard():
        result = None
        error = None
        try:
            result = run_pipeline()
        except AnalysisError as exc:
            error = str(exc)
        return render_template("dashboard.html", result=result, error=error)

    @app.route("/analysis")
    @login_required
    def analysis_view():
        try:
            result = run_pipeline()
        except AnalysisError as exc:
            flash(str(exc), "warning")
            return redirect(url_for("dashboard"))
        return render_template("analysis.html", result=result)

    @app.route("/about")
    def about():
        return render_template("about.html")

    @app.route("/outputs/<path:filename>")
    @login_required
    def protected_output(filename):
        allowed_root = (BASE_DIR / "outputs").resolve()
        requested = (allowed_root / filename).resolve()
        if allowed_root not in requested.parents or not requested.is_file():
            abort(404)
        return send_file(requested)

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        flash("Your form session expired. Please refresh the page and try again.", "warning")
        return redirect(request.referrer or url_for("home"))

    return app

def request_method_is_post():
    from flask import request
    return request.method == "POST"

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
