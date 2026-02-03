from functools import wraps
import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
import MySQLdb.cursors
import re

app = Flask(__name__)

# Disable session security (for development only)
app.config['SECRET_KEY'] = 'dev'  # Using a simple dev key
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = False

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'yash119'
app.config['MYSQL_DB'] = 'agrilive'
mysql = MySQL(app)

# Main pages (unchanged from your original code)
@app.route('/')
def index():
    if 'loggedin' in session:
        return render_template('index.html', username=session['username'], user_type=session['user_type'])
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/market')
def market():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT c.name, m.name as market_name, mp.price, mp.date FROM market_prices mp JOIN crops c ON mp.crop_id = c.crop_id JOIN markets m ON mp.market_id = m.market_id ORDER BY mp.date DESC LIMIT 50")
    prices = cursor.fetchall()
    return render_template('market.html', prices=prices)

@app.route('/future')
def future():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("""
        SELECT c.name, 
               mp.price as current_price, 
               pt.predicted_price as future_price,
               CASE 
                   WHEN pt.predicted_price > mp.price THEN 'up'
                   WHEN pt.predicted_price < mp.price THEN 'down'
                   ELSE 'stable'
               END as trend
        FROM price_trends pt
        JOIN crops c ON pt.crop_id = c.crop_id
        JOIN market_prices mp ON pt.crop_id = mp.crop_id
        WHERE mp.date = (SELECT MAX(date) FROM market_prices WHERE crop_id = pt.crop_id)
        ORDER BY c.name
    """)
    trends = cursor.fetchall()
    return render_template('future.html', trends=trends)

@app.route('/laborers')
def laborers():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM laborers WHERE availability = 'available'")
    laborers = cursor.fetchall()
    return render_template('laborers.html', laborers=laborers)

@app.route('/markets')
def markets():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM markets ORDER BY type, name")
    markets = cursor.fetchall()
    return render_template('markets.html', markets=markets)

# Authentication routes


@app.route('/farmer-login', methods=['GET', 'POST'])
def farmer_login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash('Both username and password are required', 'danger')
            return redirect(url_for('farmer_login'))

        try:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                '''SELECT * FROM users 
                WHERE username = %s AND user_type = "farmer"''',
                (username,)
            )
            account = cursor.fetchone()
            
            if account and account['password'] == password:
                # Set all session variables
                session.update({
                    'farmer_loggedin': True,
                    'farmer_id': account['user_id'],
                    'farmer_username': account['username'],
                    'farmer_name': account.get('full_name', '')
                })
                return redirect(url_for('farmer_dashboard'))
            
            flash('Invalid username or password', 'danger')
            
        except Exception as e:
            flash('Login failed. Please try again.', 'danger')
            app.logger.error(f"Login error: {str(e)}")

    return render_template('farmer-login.html')
@app.route('/farmer-register', methods=['GET', 'POST'])
def farmer_register():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        location = request.form['location']
        username = request.form['username']
        password = request.form['password']
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
        account = cursor.fetchone()
        
        if account:
            flash('Username already exists!', 'danger')
            return render_template('farmer-register.html')
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', username):
            flash('Invalid email address!', 'danger')
            return render_template('farmer-register.html')
        elif not re.match(r'[A-Za-z0-9]+', username):
            flash('Username must contain only characters and numbers!', 'danger')
            return render_template('farmer-register.html')
        else:
            cursor.execute('INSERT INTO users (username, password, full_name, phone, location, user_type) VALUES (%s, %s, %s, %s, %s, "farmer")',
                          (username, password, name, phone, location))
            mysql.connection.commit()
            flash('You have successfully registered!', 'success')
            return render_template('register-success.html', name=name)  # Pass the name to template
    
    # GET request - just show the form
    return render_template('farmer-register.html')

@app.route('/register-success')
def register_success():
    return render_template('register-success.html')

# Dashboard routes
# Admin Dashboard Route
@app.route('/admin/dashboard')  # Consistent URL pattern
def admin_dashboard():
    if not session.get('admin_loggedin'):
        flash('Please login to access dashboard', 'warning')
        return redirect(url_for('admin_login'))
    
    try:
        # Get admin stats
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # User counts
        cursor.execute("SELECT COUNT(*) as total_users FROM users")
        users = cursor.fetchone()
        
        # Recent activity
        cursor.execute("SELECT * FROM users ORDER BY created_at DESC LIMIT 5")
        recent_users = cursor.fetchall()
        
        return render_template('admin/dashboard.html',
                            username=session.get('admin_username'),
                            total_users=users['total_users'],
                            recent_users=recent_users)
    
    except Exception as e:
        flash('Error loading dashboard', 'danger')
        app.logger.error(f"Dashboard error: {str(e)}")
        return redirect(url_for('admin_login'))

# Admin Login Route (updated)
@app.route('/admin/login', methods=['GET', 'POST'])  # Note consistent URL pattern
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash('Please enter both username and password', 'danger')
            return redirect(url_for('admin_login'))
        
        try:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                '''SELECT * FROM users 
                WHERE username = %s AND user_type = 'admin' LIMIT 1''',
                (username,)
            )
            account = cursor.fetchone()
            
            if account and account['password'] == password:
                session.update({
                    'admin_loggedin': True,
                    'admin_id': account['user_id'],
                    'admin_username': account['username'],  # Changed to admin_username
                    'user_type': 'admin'
                })
                return redirect(url_for('admin_dashboard'))  # Ensure this matches
            
            flash('Invalid admin credentials', 'danger')
            
        except Exception as e:
            flash('Login failed. Please try again.', 'danger')
            app.logger.error(f"Admin login error: {str(e)}")
    
    return render_template('admin/login.html')  # Updated template path


# User Management
@app.route('/admin/manage-users')
def manage_users():
    if not admin_required():
        return redirect(url_for('admin_login'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
    users = cursor.fetchall()
    return render_template('manage-users.html', users=users)

@app.route('/admin/edit-user/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    if not admin_required():
        return redirect(url_for('admin_login'))
    
    if request.method == 'POST':
        # Handle user edit form submission
        pass
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
    user = cursor.fetchone()
    return render_template('edit-user.html', user=user)

# Crop Management
@app.route('/admin/manage-crops')
def manage_crops():
    if not admin_required():
        return redirect(url_for('admin_login'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM crops ORDER BY name")
    crops = cursor.fetchall()
    return render_template('manage-crops.html', crops=crops)

# Market Management
@app.route('/admin/manage-markets')
def manage_markets():
    if not admin_required():
        return redirect(url_for('admin_login'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM markets ORDER BY name")
    markets = cursor.fetchall()
    return render_template('manage-markets.html', markets=markets)

# Price Management
@app.route('/admin/manage-prices')
def manage_prices():
    if not admin_required():
        return redirect(url_for('admin_login'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('''
        SELECT mp.*, c.name as crop_name, m.name as market_name 
        FROM market_prices mp
        JOIN crops c ON mp.crop_id = c.crop_id
        JOIN markets m ON mp.market_id = m.market_id
        ORDER BY mp.date DESC
    ''')
    prices = cursor.fetchall()
    return render_template('manage-prices.html', prices=prices)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_loggedin'):
            flash('Admin access required', 'danger')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_loggedin', None)
    session.pop('admin_id', None)
    session.pop('admin_username', None)
    flash('You have been logged out', 'success')
    return redirect(url_for('admin_login'))



@app.route('/farmer-dashboard')
def farmer_dashboard():
    # Check if farmer is logged in
    if not session.get('farmer_loggedin'):
        flash('Please login to access dashboard', 'warning')
        return redirect(url_for('farmer_login'))

    try:
        # Get farmer-specific data
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # 1. Get basic farmer info
        cursor.execute('SELECT * FROM users WHERE user_id = %s', [session['farmer_id']])
        farmer = cursor.fetchone()
        
        # 2. Get recent market prices
        cursor.execute('''
            SELECT c.name as crop, m.name as market, mp.price, mp.date 
            FROM market_prices mp
            JOIN crops c ON mp.crop_id = c.crop_id
            JOIN markets m ON mp.market_id = m.market_id
            ORDER BY mp.date DESC LIMIT 5
        ''')
        recent_prices = cursor.fetchall()
        
        # 3. Get any other dashboard data needed
        
        return render_template('farmer-dashboard.html',
                            farmer=farmer,
                            recent_prices=recent_prices,
                            farmer_name=session.get('farmer_name'))
    
    except Exception as e:
        flash('Error loading dashboard data', 'danger')
        app.logger.error(f"Dashboard error: {str(e)}")
        return redirect(url_for('index'))



# Logout route
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


# ... (keep all your existing routes above)

# Transport routes (MOVE THESE BEFORE if __name__ block)
@app.route('/transport')
def transport():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("""
        SELECT d.*, u.username 
        FROM drivers d
        JOIN users u ON d.user_id = u.user_id
        WHERE d.availability = 'available'
    """)
    drivers = cursor.fetchall()
    return render_template('transport.html', drivers=drivers)

@app.route('/driver-login', methods=['GET', 'POST'])
def driver_login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash('Both username and password are required', 'danger')
            return redirect(url_for('driver_login'))

        try:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                '''SELECT * FROM users 
                WHERE username = %s AND user_type = "driver"''',
                (username,)
            )
            account = cursor.fetchone()
            
            if account and account['password'] == password:
                session.update({
                    'driver_loggedin': True,
                    'driver_id': account['user_id'],
                    'driver_username': account['username'],
                    'driver_name': account.get('full_name', '')
                })
                return redirect(url_for('driver_dashboard'))
            
            flash('Invalid username or password', 'danger')
            
        except Exception as e:
            flash('Login failed. Please try again.', 'danger')
            app.logger.error(f"Driver login error: {str(e)}")

    return render_template('driver-login.html')
@app.route('/driver-register', methods=['GET', 'POST'])
def driver_register():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        district = request.form['district']
        state = request.form['state']
        vehicle_type = request.form['vehicle_type']
        capacity = request.form['capacity']
        username = request.form['username']
        password = request.form['password']
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        try:
            # Start transaction
            cursor.execute("START TRANSACTION")
            
            # Check if username exists
            cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
            account = cursor.fetchone()
            
            if account:
                flash('Username already exists!', 'danger')
                return render_template('driver-register.html')
            elif not re.match(r'[A-Za-z0-9]+', username):
                flash('Username must contain only characters and numbers!', 'danger')
                return render_template('driver-register.html')
            
            # Create user account - MODIFIED to use 'driver' enum value
            cursor.execute('''
                INSERT INTO users (username, password, full_name, phone, user_type) 
                VALUES (%s, %s, %s, %s, 'driver')
            ''', (username, password, name, phone))
            user_id = cursor.lastrowid
            
            # Create driver profile
            cursor.execute('''
                INSERT INTO drivers (user_id, full_name, mobile, district, state, vehicle_type, capacity_kg) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            ''', (user_id, name, phone, district, state, vehicle_type, capacity))
            
            # Commit transaction
            mysql.connection.commit()
            flash('You have successfully registered as a driver!', 'success')
            return redirect(url_for('register_success'))
            
        except Exception as e:
            # Rollback on error
            mysql.connection.rollback()
            flash('An error occurred during registration. Please try again.', 'danger')
            app.logger.error(f"Registration error: {str(e)}")
            return render_template('driver-register.html')
        
        finally:
            cursor.close()
    
    return render_template('driver-register.html')

@app.route('/driver-dashboard')
def driver_dashboard():
    if not session.get('driver_loggedin'):
        flash('Please login to access dashboard', 'warning')
        return redirect(url_for('driver_login'))

    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Get driver info
        cursor.execute('SELECT * FROM drivers WHERE user_id = %s', [session['driver_id']])
        driver = cursor.fetchone()
        
        return render_template('driver-dashboard.html',
                            driver=driver,
                            driver_name=session.get('driver_name'))
    
    except Exception as e:
        flash('Error loading dashboard data', 'danger')
        app.logger.error(f"Driver dashboard error: {str(e)}")
        return redirect(url_for('index'))

@app.route('/add_crop', methods=['POST'])
def add_crop():
    # First check if farmer is logged in
    if not session.get('farmer_loggedin'):
        flash('Please login to add crops', 'danger')
        return redirect(url_for('farmer_login'))
    
    if request.method == 'POST':
        crop_type = request.form['crop_type']
        quantity = float(request.form['quantity'])
        price_per_ton = float(request.form['price_per_ton'])
        harvest_date = request.form['harvest_date']
        
        # Get farmer_id from session (correct variable name)
        farmer_id = session.get('farmer_id')
        
        try:
            cursor = mysql.connection.cursor()
            cursor.execute('''
                INSERT INTO farmer_crops 
                (farmer_id, crop_type, quantity, price_per_ton, harvest_date) 
                VALUES (%s, %s, %s, %s, %s)
            ''', (farmer_id, crop_type, quantity, price_per_ton, harvest_date))
            mysql.connection.commit()
            flash('Crop added successfully!', 'success')
        except Exception as e:
            mysql.connection.rollback()
            flash(f'Error adding crop: {str(e)}', 'danger')
            app.logger.error(f"Crop add error: {str(e)}")
        finally:
            cursor.close()
        
        return redirect(url_for('farmer_dashboard'))

# Similar routes would be needed for edit_crop and delete_crop

if __name__ == '__main__':
    app.run(debug=True)

