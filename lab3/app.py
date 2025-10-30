from flask import Flask, request, render_template, make_response, session, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import re

app = Flask(__name__)
app.secret_key = "supersecretkey"

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Для доступа необходимо войти"
login_manager.login_message_category = "warning"

class User(UserMixin):
    def __init__(self, user_id):
        self.id = user_id

users = {"user": {"password": "qwerty"}}

@login_manager.user_loader
def load_user(user_id):
    return User(user_id) if user_id in users else None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/params')
def show_params():
    return render_template('params.html')

@app.route('/headers')
def show_headers():
    return render_template('headers.html')

@app.route('/cookies')
def handle_cookies():
    cookie_name = 'flask_cookie'
    cookie_exists = cookie_name in request.cookies
    current_cookies = dict(request.cookies)
    
    response = make_response(render_template(
        'cookies.html',
        cookie_exists=cookie_exists,
        cookies=current_cookies
    ))
    
    if cookie_exists:
        response.delete_cookie(cookie_name)
    else:
        response.set_cookie(cookie_name, 'sample_value', max_age=60*60*24*7)
    
    return response

@app.route('/form', methods=['GET', 'POST'])
def handle_form():
    form_data = request.form if request.method == 'POST' else None
    return render_template('form.html', form_data=form_data)

@app.route('/phone', methods=['GET', 'POST'])
def phone_form():
    error = None
    formatted_phone = None
    phone_value = ''
    
    if request.method == 'POST':
        phone_value = request.form.get('phone', '').strip()
        if not re.fullmatch(r'^[\d+\-() .]*$', phone_value):
            error = 'invalid_chars'
        else:
            digits = re.sub(r'\D', '', phone_value)
            start_with_7_or_8 = digits.startswith(('7', '8')) if digits else False
            required_length = 11 if start_with_7_or_8 else 10
            
            if len(digits) != required_length:
                error = 'invalid_length'
            else:
                if len(digits) == 11 and start_with_7_or_8:
                    digits = digits[1:]
                
                formatted_phone = f"8-{digits[:3]}-{digits[3:6]}-{digits[6:8]}-{digits[8:10]}"

    return render_template(
        'phone.html',
        error=error,
        formatted_phone=formatted_phone,
        phone_value=phone_value
    )

@app.route('/visits')
def visits():
    session['visits'] = session.get('visits', 0) + 1
    return render_template('visits.html', visits=session['visits'])

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember') == 'on'
        next_page = request.form.get('next') or request.args.get('next')
        
        if username in users and password == users[username]['password']:
            user = User(username)
            login_user(user, remember=remember)
            flash('Вы успешно вошли!', 'success')
            return redirect(next_page or url_for('index'))
        
        flash('Неверные учетные данные', 'danger')
        return render_template('login.html', next=next_page)
    
    next_page = request.args.get('next')
    return render_template('login.html', next=next_page)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/secret')
@login_required
def secret():
    return render_template('secret.html')

if __name__ == '__main__':
    app.run(debug=True)