from flask import Blueprint, request, jsonify, session, redirect, url_for
from db import mysql
from functools import wraps

water_bp = Blueprint('water', __name__)


# Protect routes — if not logged in, send to login page
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


# Log water intake
@water_bp.route('/api/log-water', methods=['POST'])
@login_required
def log_water():
    data      = request.get_json()
    amount_ml = data.get('amount_ml')

    if not amount_ml:
        return jsonify({'error': 'Amount is required'}), 400

    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO water_logs (user_id, amount_ml)
            VALUES (%s, %s)
        """, (session['user_id'], amount_ml))
        mysql.connection.commit()
        cur.close()
        return jsonify({'message': 'Water logged successfully'})

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Get today's total water intake for the logged in user
@water_bp.route('/api/water-today')
@login_required
def water_today():
    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT SUM(amount_ml) as total_ml
            FROM water_logs
            WHERE user_id = %s
            AND DATE(logged_at) = CURDATE()
        """, (session['user_id'],))
        result = cur.fetchone()
        cur.close()
        return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500
