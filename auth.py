from functools import wraps
from flask import session, flash, redirect, url_for, abort

def login_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if "username" not in session:
            flash("Silakan login dahulu", "warning")
            return redirect(url_for("login"))
        return f(*a, **kw)
    return wrapper

def role_required(*roles):
    def deco(f):
        @wraps(f)
        def wrapper(*a, **kw):
            if session.get("role") not in roles:
                abort(403)
            return f(*a, **kw)
        return wrapper
    return deco