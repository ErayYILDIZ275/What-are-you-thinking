from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.secret_key = "SECRETKEY"

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(30), nullable=False)
    password = db.Column(db.String(30), nullable=False)
    thoughts = db.Column(db.String(750))

@app.route("/", methods=["GET", "POST"])
def index():
    error = ''
    if request.method == "POST":
        thoughts = request.form["thoughts"]
        try:
            current_user = User.query.get(session["user_id"])
            current_user.thoughts = thoughts

            db.session.commit()
        except:
            error = 'Please log in first'
            return render_template("index.html", error=error)

    return render_template('index.html')

@app.route("/register", methods=["GET", "POST"])
def register():
    error = ''
    if request.method == "POST":
        regUsername = request.form["username"]
        regPassword = request.form["password"]
        
        hashedpassword = generate_password_hash(regPassword, method="pbkdf2:sha256", salt_length=16)

        userQuery = User.query.all()
        for user1 in userQuery:
            if regUsername == user1.username:
                error = 'That username is taken'
                return render_template('register.html', error=error)

        user = User(username=regUsername, password=hashedpassword)
        db.session.add(user)
        db.session.commit()
        return redirect("/login")
    
    else:
        return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    error = ''
    if request.method == "POST":
        formUsername = request.form["username"]
        formPassword = request.form["password"]
        
        user_count = User.query.count()
        if user_count == 0:
            error = 'The database is empty, please make a new account'
            return render_template("register.html", error=error)

        else:
            users_db = User.query.all()
            for user in users_db:
                if formUsername == user.username and check_password_hash(user.password, formPassword):
                    session["user_id"] = user.id
                    print(f"Logged in as {User.query.get(session["user_id"])}")
                    return redirect('/')
                else:
                    error = 'Invalid username or password'
        
            return render_template('login.html', error=error)

    return render_template('login.html')

@app.route("/otherusers", methods=["GET", "POST"])
def otherthoughts():
    error = ''
    userthoughts = ''
    useristhinking = '' 

    if request.method == "POST":
        usernameQuery = request.form["username"]

        user_count = User.query.count()
        if user_count == 0:
            error = 'The database is empty'
            return render_template("otherthoughts.html", error=error)

        else:
            userQuery = User.query.all()
            for user in userQuery:
                if usernameQuery == user.username:
                    userthoughts = user.thoughts
                    useristhinking = 'This user is thinking:'
                    return render_template("otherthoughts.html", userthoughts=userthoughts, useristhinking=useristhinking)
    
            error = 'Invalid username'
            return render_template("otherthoughts.html", error=error)

    return render_template("otherthoughts.html", error=error)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
