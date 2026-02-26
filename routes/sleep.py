from flask import Blueprint, request, jsonify, session, redirect, url_for
from db import mysql
from functools import wraps

sleep_bp = Blueprint('sleep', __name__)


# Protect routes — if not logged in, send to login page
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


# Log sleep
@sleep_bp.route('/api/log-sleep', methods=['POST'])
@login_required
def log_sleep():
    data    = request.get_json()
    hours   = data.get('hours')
    quality = data.get('quality')

    if not hours:
        return jsonify({'error': 'Hours are required'}), 400

    if quality not in ['poor', 'fair', 'good', 'excellent']:
        return jsonify({'error': 'Invalid quality value'}), 400

    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO sleep_logs (user_id, hours, quality)
            VALUES (%s, %s, %s)
        """, (session['user_id'], hours, quality))
        mysql.connection.commit()
        cur.close()
        return jsonify({'message': 'Sleep logged successfully'})

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Get last night's sleep for the logged in user
@sleep_bp.route('/api/sleep-today')
@login_required
def sleep_today():
    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT hours, quality
            FROM sleep_logs
            WHERE user_id = %s
            AND DATE(logged_at) = CURDATE()
            ORDER BY logged_at DESC
            LIMIT 1
        """, (session['user_id'],))
        result = cur.fetchone()
        cur.close()

        if not result:
            return jsonify({'message': 'No sleep logged today'})

        return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

