from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from db import mysql
from functools import wraps

nutrition_bp = Blueprint('nutrition', __name__)


# Protect routes — if not logged in, send to login page
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


@nutrition_bp.route('/home')
@login_required
def home():
    return render_template('home.html', username=session['username'])


# Autocomplete — user types "ch" → returns ["Chicken Breast"]
@nutrition_bp.route('/api/search')
@login_required
def search_food():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify([])

    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT DISTINCT food_name
            FROM food_items
            WHERE food_name LIKE %s
            LIMIT 10
        """, (f'{query}%',))
        results = [row['food_name'] for row in cur.fetchall()]
        cur.close()
        return jsonify(results)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# After user picks a food → return its serving sizes
@nutrition_bp.route('/api/serving-sizes')
@login_required
def get_serving_sizes():
    food_name = request.args.get('food_name', '').strip()
    if not food_name:
        return jsonify({'error': 'Food name required'}), 400

    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT id, serving_size
            FROM food_items
            WHERE food_name = %s
        """, (food_name,))
        results = cur.fetchall()
        cur.close()
        return jsonify(results)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# After user picks serving size → return nutrition info
@nutrition_bp.route('/api/nutrition', methods=['POST'])
@login_required
def get_nutrition():
    data = request.get_json()
    food_name = data.get('food_name',    '').strip()
    serving_size = data.get('serving_size', '').strip()

    if not food_name or not serving_size:
        return jsonify({'error': 'Food name and serving size required'}), 400

    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT calories, proteins, carbs, fats
            FROM food_items
            WHERE food_name = %s AND serving_size = %s
        """, (food_name, serving_size))
        row = cur.fetchone()
        cur.close()

        if not row:
            return jsonify({'error': 'Food not found'}), 404

        return jsonify(row)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# User logs a food entry to their daily log
@nutrition_bp.route('/api/log-food', methods=['POST'])
@login_required
def log_food():
    data = request.get_json()
    food_item_id = data.get('food_item_id')
    quantity = data.get('quantity', 1)

    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO food_logs (user_id, food_item_id, quantity)
            VALUES (%s, %s, %s)
        """, (session['user_id'], food_item_id, quantity))
        mysql.connection.commit()
        cur.close()
        return jsonify({'message': 'Food logged successfully'})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@nutrition_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

# Get today's total nutrition for dashboard
@nutrition_bp.route('/api/food-today')
@login_required
def food_today():
    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT
                SUM(f.calories * l.quantity) as total_calories,
                SUM(f.proteins * l.quantity) as total_proteins,
                SUM(f.carbs    * l.quantity) as total_carbs,
                SUM(f.fats     * l.quantity) as total_fats
            FROM food_logs l
            JOIN food_items f ON l.food_item_id = f.id
            WHERE l.user_id = %s
            AND DATE(l.logged_at) = CURDATE()
        """, (session['user_id'],))
        result = cur.fetchone()
        cur.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@nutrition_bp.route('/api/targets')
@login_required
def get_targets():
    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT daily_calories, daily_protein,
                   daily_carbs, daily_fats, daily_water_ml, bmi
            FROM user_profiles
            WHERE user_id = %s
        """, (session['user_id'],))
        result = cur.fetchone()
        cur.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
# Get user's personal daily targets


