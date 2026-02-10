from flask import Blueprint, render_template, request, redirect, url_for, session, current_app

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html", next=request.args.get("next", ""))

    username = (request.form.get("username") or "").strip()
    password = (request.form.get("password") or "").strip()
    next_url = (request.form.get("next") or "").strip()

    cfg_user = current_app.config.get("LOGIN_USER")
    cfg_pass = current_app.config.get("LOGIN_PASSWORD")

    if username == cfg_user and password == cfg_pass:
        session["logged_in"] = True
        session["user"] = username
        # Redireciona apenas para caminhos internos
        if not next_url.startswith("/"):
            next_url = ""
        return redirect(next_url or url_for("main.index"))

    return render_template(
        "login.html",
        error="Usuario ou senha invalidos.",
        username=username,
        next=next_url
    )


@auth_bp.route("/logout", methods=["GET"])
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
