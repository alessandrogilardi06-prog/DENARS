from flask import Flask, flash, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from database import *
from helpers import *
from parser import *

app = Flask(__name__)

app.secret_key = "secret_key123"

tables_db()

@app.route("/")             #main page
@login_required
def index():
    x = sql("SELECT * FROM operations WHERE user_id=?", 
            session["user_id"])
    
    if len(x) != 0:

        user = sql("SELECT * FROM users WHERE id=?", session["user_id"])

        operations = sql("""SELECT DISTINCT datetime AS date, SUM(import) AS tot 
        FROM operations 
        WHERE user_id=? 
        GROUP BY datetime 
        ORDER BY datetime;""",
        session["user_id"])

        #outflows of money 
        outflow = sql("""SELECT DISTINCT datetime, SUM(import) AS outflows 
        FROM operations 
        WHERE user_id=? 
        GROUP BY datetime 
        ORDER BY datetime;""",
        session["user_id"])
        print(outflow)
        
        #inflows of money
        inflow = sql("""SELECT DISTINCT datetime, SUM(import) AS inflows 
        FROM operations 
        WHERE user_id=? 
        GROUP BY datetime 
        ORDER BY datetime""",
        session["user_id"])

        
        labels = [row["date"] for row in operations]
        
        outflows = []
        for row in outflow:
            if row["outflows"] > 0:
                outflows.append(0)
            else:
                outflows.append(row["outflows"])


        inflows = []
        for row in inflow:
            if row["inflows"] < 0:
                inflows.append(0)
            else:
                inflows.append(row["inflows"])

        #checking the type of the transaction
        type = sql("""SELECT DISTINCT type, COUNT(type) as count 
        FROM operations 
        WHERE user_id=? 
        GROUP BY type 
        ORDER BY type;""",
        session["user_id"])

        type_inflow = sql("""SELECT DISTINCT type, COUNT(type) as count 
        FROM operations 
        WHERE user_id=? AND import>=0 
        GROUP BY type
        ORDER BY datetime;""",
        session["user_id"])

        type_outflow = sql("""SELECT DISTINCT type, COUNT(type) as count 
        FROM operations 
        WHERE user_id=? AND import<=0 
        GROUP BY type
        ORDER BY datetime;""",
        session["user_id"])

        types_single_inflow = [row["type"] for row in type_inflow]
        count_single_inflow = [row["count"] for row in type_inflow]

        types_single_outflow = [row["type"] for row in type_outflow]
        count_single_outflow = [row["count"] for row in type_outflow]
        

        types=[row["type"] for row in type]
        count=[row["count"] for row in type]


        #calculating the monthly outflows
        month = []
        m_outflow = []
        x = 0
        of = 0
        for i,row in enumerate(outflow):
            date = row["datetime"]
            date = datetime.strptime(date, "%Y-%m-%d")
            date = date.strftime("%Y-%m")
            
            if row["outflows"] > 0:
                outf = 0
            else:
                outf = row["outflows"]

            if date not in month:
                if i != 0:
                    m_outflow.append(x)
                    x = 0
                month.append(date)
                x = x + outf
            else:
                x = x + outf

            if i== len(outflow)-1:
                m_outflow.append(x)
        
        average_m_outflow = round((sum(m_outflow)/len(m_outflow)) * -1, 2) 
        tot_outflow = sum(m_outflow) * -1


        #calculating the monthly inflows
        month2 = []
        m_inflow = []
        x = 0
        for i,row in enumerate(inflow):
            date = row["datetime"]
            date = datetime.strptime(date, "%Y-%m-%d")
            date = date.strftime("%Y-%m")

            if row["inflows"] < 0:
                inf = 0
            else:
                inf = row["inflows"]

            if date not in month2:
                if i != 0:
                    m_inflow.append(x)
                    x = 0
                month2.append(date)
                x = x + inf
            else:
                x = x + inf

            if i== len(inflow)-1:
                m_inflow.append(x)

            
        return render_template("index.html", username = user[0]["username"], 
        labels = labels, 
        inflows = inflows, 
        outflows = outflows,
        types = types,
        count = count,
        month = month,
        m_outflow = m_outflow,
        month2 = month2,
        m_inflow = m_inflow,
        types_single_inflow = types_single_inflow,
        types_single_outflow = types_single_outflow,
        count_single_inflow = count_single_inflow,
        count_single_outflow = count_single_outflow,
        average_m_outflow = average_m_outflow,
        tot_outflow = tot_outflow

        )


    else:
        
        return render_template("upload.html")


@app.route("/login", methods=["GET", "POST"])               #for the login
def login():
    
    session.clear()

    if request.method == "POST":
        #verrifing that the user gives username and password
        username = request.form.get("username")
        password = request.form.get("password")
        if not username:
            return apology("must provide username", 400)
        
        if not password:
            return apology("must provide password", 400)

        #getting the name and password

        rows = sql("SELECT * FROM users WHERE username=?", username)
        if len(rows) != 1: 
            return apology("username wrong", 400)
        elif not check_password_hash(rows[0]["hash"], password):
            return apology("password wrong")
        
        #remember the user who logged in
        session["user_id"] = rows[0]["id"]

        return redirect("/")

        return render_template("index.html")
    else:
        return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect("/")


@app.route("/register", methods=["GET", "POST"])            #for register
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        #ensure that the user gave name and password
        if not username:
            return apology("must provide username", 400)
        
        if not password:
            return apology("must provide password", 400)
        
        #2 password matching
        if password != request.form.get("confirmation"):
            return apology("the confirmation needs to be equal to the password", 400)
        
        #ensure that the username that the user gave is unique
        unique = sql("SELECT username FROM users WHERE username=?;",username)
        if unique:
            return apology("the username is not unique", 300)

        #creating the user
        sql("INSERT INTO users(username, hash) VALUES(?,?)", username, generate_password_hash(password))

        return redirect("/login")

    else:
        
        return render_template("register.html")



@app.route("/delete", methods = ["POST", "GET"])                    #for deleting a user
def delete():
    if request.method == "POST":
        #ensure that the user gave a username and a password

        username = request.form.get("username")
        password = request.form.get("password")

        if not username:
            return apology("no username given")
        elif not password:
            return apology("no password given")
        
        #ensure that the user exist, that the two password are the same and they are right

        if password != request.form.get("confirmation"):
            return apology("the confirmation and the password are edifferent", 300)
        
        if not password_with_username(username, password):
            return apology("wrong username or password")
        
        #delete the user from the sql table

        
        sql("DELETE FROM users WHERE username=?;", username)

        return render_template("register.html")
        

    else:
        return render_template("delete.html")

@app.route("/upload", methods = ["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        file = request.files.get("file")
        lenguage = request.form.get("lenguage")
        if not file or file.filename == "":
            return apology("no file uploaded")
        #understand if the file is a pdf or a csv/txt file
        
        reader = csv_to_dict(file, lenguage)
        if reader is False:
            return apology("wrong format given")
        
        dict = dict_to_dict(reader, lenguage)
        if dict is False:
            return apology("something went wrong")
        
        for d in dict:
            sql(
                "INSERT INTO operations(user_id, datetime, type, import, description) VALUES(?,?,?,?,?);", 
            session["user_id"],
            d["datetime"], 
            d["type"], 
            d["import"], 
            d["description"]
            )
        
        return redirect("/")
    
    else:
        return render_template("upload.html")



@app.route("/del_memory", methods = ["POST", "GET"])
@login_required
def del_memory():
    if request.method == "POST":
        password = request.form.get("password")
        if not password_with_id(password):
            return apology("password wrong")
        sql("DELETE FROM operations WHERE user_id=?;", session["user_id"])
        return redirect("/")
    else:
        return render_template("del_memory.html")
    

#used AI to debug this part, before using Gemini I debug it myself.