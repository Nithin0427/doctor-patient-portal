from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.secret_key = "supersecret"

# Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
db = SQLAlchemy(app)

# User Model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_type = db.Column(db.String(20), nullable=False)   # Patient / Doctor
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    profile_pic = db.Column(db.String(200), nullable=True)
    address_line1 = db.Column(db.String(200))
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    pincode = db.Column(db.String(20))

    # Patient fields
    checkup_times = db.Column(db.String(200))
    consulted_doctors = db.Column(db.String(200))
    bill_amount = db.Column(db.Float)

    # Doctor fields
    patients_checked = db.Column(db.String(500))
    number_of_patients = db.Column(db.Integer)
    fee_details = db.Column(db.String(200))

# Create DB if not exists
if not os.path.exists("users.db"):
    with app.app_context():
        db.create_all()

# Routes
@app.route("/")
def home():
    return redirect(url_for("login"))
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        user_type = request.form["user_type"]

        # ✅ Handle profile picture
        file = request.files.get("profile_pic")
        filename = None
        if file and file.filename != "":
            upload_folder = os.path.join("static", "uploads")
            os.makedirs(upload_folder, exist_ok=True)
            filename = file.filename
            file.save(os.path.join(upload_folder, filename))

        # ✅ Password confirm check
        if request.form["password"] != request.form["confirm_password"]:
            return "Passwords do not match!"

        user = User(
            user_type=user_type,
            first_name=request.form["first_name"],
            last_name=request.form["last_name"],
            username=request.form["username"],
            email=request.form["email"],
            password=request.form["password"],
            profile_pic=filename,   # ✅ save only file name
            address_line1=request.form["address_line1"],
            city=request.form["city"],
            state=request.form["state"],
            pincode=request.form["pincode"],
            checkup_times=request.form.get("checkup_times"),
            consulted_doctors=request.form.get("consulted_doctors"),
            bill_amount=request.form.get("bill_amount"),
            patients_checked=request.form.get("patients_checked"),
            number_of_patients=request.form.get("number_of_patients"),
            fee_details=request.form.get("fee_details")
        )
        db.session.add(user)
        db.session.commit()
        return redirect(url_for("login"))
    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session["user_id"] = user.id
            if user.user_type == "Patient":
                return redirect(url_for("patient_dashboard"))
            else:
                return redirect(url_for("doctor_dashboard"))
        else:
            return "Invalid credentials!"
    return render_template("login.html")

@app.route("/patient_dashboard")
def patient_dashboard():
    user = User.query.get(session["user_id"])
    return render_template("patient_dashboard.html", user=user)

@app.route("/doctor_dashboard")
def doctor_dashboard():
    user = User.query.get(session["user_id"])
    return render_template("doctor_dashboard.html", user=user)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
