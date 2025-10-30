from flask import Flask, request, render_template, make_response
import re

app = Flask(__name__)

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

if __name__ == '__main__':
    app.run(debug=True)