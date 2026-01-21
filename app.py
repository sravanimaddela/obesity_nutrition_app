from flask import Flask, render_template, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_migrate import Migrate
from config import Config
from models import db, User, PatientData
from forms import RegistrationForm, LoginForm, PatientForm

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful. Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid credentials')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    data = PatientData.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', data=data)

@app.route('/form', methods=['GET', 'POST'])
@login_required
def form():
    form = PatientForm()
    if form.validate_on_submit():
        bmi = None
        recommendations = "Consult a doctor for personalized advice."
        if form.height.data and form.weight.data:
            h = form.height.data / 100
            bmi = round(form.weight.data / (h*h), 2)
            if bmi < 18.5:
                recommendations = "Underweight: Increase calorie intake."
            elif bmi < 25:
                recommendations = "Normal: Maintain diet and exercise."
            elif bmi < 30:
                recommendations = "Overweight: Start calorie control."
            else:
                recommendations = "Obese: Medical supervision required."

        data = PatientData(
            user_id=current_user.id,
            name=form.name.data,
            age=form.age.data,
            chronic_diseases=form.chronic_diseases.data,
            issues=form.issues.data,
            height=form.height.data,
            weight=form.weight.data,
            bmi=bmi,
            recommendations=recommendations
        )
        db.session.add(data)
        db.session.commit()
        flash("Data saved successfully")
        return redirect(url_for('dashboard'))

    return render_template('form.html', form=form)

if __name__ == "__main__":
    app.run(debug=True)
