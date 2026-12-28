from functools import wraps
from flask import redirect, render_template, session
from werkzeug.security import check_password_hash, generate_password_hash

from database import *

def login_required(f):
    @wraps(f)

    def verifier(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")

        return f(*args, **kwargs)

    return verifier


def apology(error, number=400):

        return render_template("apology.html", error = error, number = number)



def password_with_username(username, password):
    rows = sql("SELECT * FROM users WHERE username=?", username)
    if len(rows) != 1: 
        return False
    elif not check_password_hash(rows[0]["hash"], password):
        return False
    return True


def password_with_id(password):
    x = sql("SELECT * FROM users WHERE id=?;", session["user_id"])
    if not check_password_hash(x[0]["hash"], password):
        return False
    return True