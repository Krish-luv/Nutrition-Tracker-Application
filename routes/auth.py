from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from db import mysql, bcrypt

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':

        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        try:
            cur = mysql.connection.cursor()
            cur.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cur.fetchone()
            cur.close()

            # Check user exists and password matches hash
            if user and bcrypt.check_password_hash(user['password'], password):
                session['user_id']  = user['id']
                session['username'] = user['username']
                flash('Welcome back!', 'success')
                return redirect(url_for('nutrition.home'))
            else:
                flash('Invalid username or password.', 'error')

        except Exception as e:
            flash(f'Login failed: {str(e)}', 'error')

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.login'))