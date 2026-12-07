import re
import time
import uuid

from flask import Blueprint, redirect, render_template, request, url_for

from ..stores import get_store

bp = Blueprint("site", __name__)

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@bp.get("/")
def index():
    return render_template("index.html", sent=request.args.get("sent") == "1", errors={}, form={})


@bp.post("/contact")
def contact():
    form = {k: request.form.get(k, "").strip() for k in ("name", "email", "body")}
    if request.form.get("website"):  # honeypot: humans never see this field
        return redirect(url_for("site.index", sent=1, _anchor="contact"), code=303)

    errors = {}
    if not form["name"] or len(form["name"]) > 120:
        errors["name"] = "Enter your name (up to 120 characters)."
    if not EMAIL.match(form["email"]) or len(form["email"]) > 254:
        errors["email"] = "Enter an email address we can reply to."
    if not form["body"] or len(form["body"]) > 4000:
        errors["body"] = "Write a message (up to 4,000 characters)."
    if errors:
        return render_template("index.html", sent=False, errors=errors, form=form), 422

    get_store().add_message(uuid.uuid4().hex, int(time.time()), form["name"], form["email"], form["body"])
    return redirect(url_for("site.index", sent=1, _anchor="contact"), code=303)


@bp.get("/privacy")
def privacy():
    return render_template("privacy.html")


@bp.get("/data-policy")
def data_policy():
    return render_template("data_policy.html")


@bp.get("/healthz")
def healthz():
    return {"ok": True, "backend": get_store().backend}
