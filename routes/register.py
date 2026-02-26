from flask import Blueprint, render_template, request, redirect, url_for, flash
from db import mysql, bcrypt

register_bp = Blueprint('register', __name__)


def calculate_targets(weight, height, age, gender, goal):

    # Different BMR formula for male and female
    if gender == 'male':
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    # Adjust calories based on goal
    if goal == 'lose':
        calories = bmr - 500
    elif goal == 'gain':
        calories = bmr + 500
    else:
        calories = bmr

    protein  = weight * 0.8
    carbs    = (calories * 0.50) / 4
    fats     = (calories * 0.25) / 9
    water_ml = int(weight * 35)

    # BMI = weight divided by height in meters squared
    height_m = height / 100
    bmi      = round(weight / (height_m * height_m), 2)

    return {
        'daily_calories': round(calories, 2),
        'daily_protein':  round(protein,  2),
        'daily_carbs':    round(carbs,    2),
        'daily_fats':     round(fats,     2),
        'daily_water_ml': water_ml,
        'bmi':            bmi
    }


@register_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':

        username = request.form.get('username', '').strip()
        email    = request.form.get('email',    '').strip()
        password = request.form.get('password', '')
        age      = int(request.form.get('age'))
        gender   = request.form.get('gender')
        weight   = float(request.form.get('weight'))
        height   = float(request.form.get('height'))
        goal     = request.form.get('goal')

        # Never store plain password — always hash it
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')

        try:
            cur = mysql.connection.cursor()

            cur.execute("""
                INSERT INTO users (username, email, password)
                VALUES (%s, %s, %s)
            """, (username, email, hashed_pw))

            user_id = cur.lastrowid

            targets = calculate_targets(weight, height, age, gender, goal)

            # bmi column added to insert
            cur.execute("""
                INSERT INTO user_profiles
                (user_id, age, gender, weight_kg, height_cm, goal, bmi,
                 daily_calories, daily_protein, daily_carbs, daily_fats, daily_water_ml)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                user_id, age, gender, weight, height, goal,
                targets['bmi'],
                targets['daily_calories'], targets['daily_protein'],
                targets['daily_carbs'],    targets['daily_fats'],
                targets['daily_water_ml']
            ))

            mysql.connection.commit()
            cur.close()

            flash('Account created! Please log in.', 'success')
            return redirect(url_for('auth.login'))

        except Exception as e:
            mysql.connection.rollback()
            flash(f'Registration failed: {str(e)}', 'error')

    return render_template('register.html')