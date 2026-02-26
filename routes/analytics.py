from flask import Blueprint, jsonify, session, redirect, url_for
from db import mysql
from functools import wraps

analytics_bp = Blueprint('analytics', __name__)


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


@analytics_bp.route('/api/monthly-data')
@login_required
def monthly_data():
    try:
        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT DATE(l.logged_at) as date,
                   SUM(f.calories * l.quantity) as value
            FROM food_logs l
            JOIN food_items f ON l.food_item_id = f.id
            WHERE l.user_id = %s
            AND l.logged_at >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
            GROUP BY DATE(l.logged_at)
            ORDER BY date ASC
        """, (session['user_id'],))
        calories = cur.fetchall()

        cur.execute("""
            SELECT DATE(logged_at) as date,
                   SUM(amount_ml) as value
            FROM water_logs
            WHERE user_id = %s
            AND logged_at >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
            GROUP BY DATE(logged_at)
            ORDER BY date ASC
        """, (session['user_id'],))
        water = cur.fetchall()

        cur.execute("""
            SELECT DATE(logged_at) as date,
                   AVG(hours) as value
            FROM sleep_logs
            WHERE user_id = %s
            AND logged_at >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
            GROUP BY DATE(logged_at)
            ORDER BY date ASC
        """, (session['user_id'],))
        sleep = cur.fetchall()

        cur.close()

        return jsonify({
            'calories': [{'date': str(r['date']), 'value': float(r['value'] or 0)} for r in calories],
            'water':    [{'date': str(r['date']), 'value': float(r['value'] or 0)} for r in water],
            'sleep':    [{'date': str(r['date']), 'value': float(r['value'] or 0)} for r in sleep],
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500