from flask import Flask, render_template, request, redirect, url_for, session
import pymysql
from datetime import date

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Database Connection Configuration
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="1195",
        database="hotel_management",
        cursorclass=pymysql.cursors.DictCursor
    )

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM customers WHERE email=%s AND password=%s", (email, password))
            user = cursor.fetchone()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['name']
            session['is_owner'] = user['email'] == 'admin@example.com'  # Admin login check
            return redirect(url_for('dashboard'))
        else:
            return "Invalid Credentials"
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']
        
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute("INSERT INTO customers (name, email, phone, password) VALUES (%s, %s, %s, %s)", (name, email, phone, password))
            connection.commit()
        
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' in session:
        return render_template('dashboard.html', username=session['username'], is_owner=session.get('is_owner', False))
    return redirect(url_for('login'))

# Room listing for users
@app.route('/rooms')
def rooms():
    connection = get_db_connection()
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM rooms WHERE availability=1")
        rooms = cursor.fetchall()
    return render_template('rooms.html', rooms=rooms)

# Booking request by a user
@app.route('/book_room/<int:room_id>', methods=['POST'])
def book_room(room_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    check_in = request.form['check_in']
    check_out = request.form['check_out']
    
    connection = get_db_connection()
    with connection.cursor() as cursor:
        cursor.execute("INSERT INTO bookings (customer_id, room_id, booking_date, check_in, check_out, approved) VALUES (%s, %s, %s, %s, %s, %s)",
                       (user_id, room_id, date.today(), check_in, check_out, False))
        connection.commit()
    
    return "Your booking request has been submitted and is pending approval."

# Admin route to view pending requests
@app.route('/admin')
def admin_panel():
    if 'user_id' not in session or not session.get('is_owner'):
        return redirect(url_for('login'))
    
    connection = get_db_connection()
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT b.booking_id, b.check_in, b.check_out, r.room_number, c.name, b.approved
            FROM bookings b
            JOIN rooms r ON b.room_id = r.room_id
            JOIN customers c ON b.customer_id = c.id
            WHERE b.approved = 0
        """)
        pending_requests = cursor.fetchall()
    
    return render_template('admin.html', pending_requests=pending_requests)

# Admin approves or rejects a booking
@app.route('/approve_booking/<int:booking_id>', methods=['POST'])
def approve_booking(booking_id):
    if 'user_id' not in session or not session.get('is_owner'):
        return redirect(url_for('login'))
    
    approval_action = request.form['action']  # Can be "approve" or "reject"
    
    connection = get_db_connection()
    with connection.cursor() as cursor:
        if approval_action == "approve":
            cursor.execute("UPDATE bookings SET approved = 1 WHERE booking_id = %s", (booking_id,))
            cursor.execute("""
                UPDATE rooms
                SET availability = 0
                WHERE room_id = (SELECT room_id FROM bookings WHERE booking_id = %s)
            """, (booking_id,))
        else:
            cursor.execute("DELETE FROM bookings WHERE booking_id = %s", (booking_id,))
        connection.commit()
    
    return redirect(url_for('admin_panel'))

if __name__ == '__main__':
    app.run(debug=True)
