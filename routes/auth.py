from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash, session
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from models.user import User, db
from datetime import timedelta
import re

auth = Blueprint('auth', __name__)

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not re.search(r'[A-Za-z]', password):
        return False, "Password must contain letters"
    if not re.search(r'[0-9]', password):
        return False, "Password must contain numbers"
    return True, "Password is valid"

# API Routes
@auth.route('/api/auth/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        username = data.get('username', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        # Validation
        if not username or not email or not password:
            return jsonify({'error': 'Username, email, and password are required'}), 400
        
        if len(username) < 3:
            return jsonify({'error': 'Username must be at least 3 characters long'}), 400
        
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        is_valid, message = validate_password(password)
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Check if user exists
        if User.get_by_username(username):
            return jsonify({'error': 'Username already exists'}), 409
        
        if User.get_by_email(email):
            return jsonify({'error': 'Email already exists'}), 409
        
        # Create user
        user = User.create_user(username, email, password)
        
        return jsonify({
            'message': 'User created successfully',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        username = data.get('username', '').strip()
        password = data.get('password', '')
        totp_code = data.get('totp_code', '').strip()
        
        if not username or not password:
            return jsonify({'error': 'Username and password are required'}), 400
        
        # Find user
        user = User.get_by_username(username) or User.get_by_email(username)
        
        if not user or not user.check_password(password):
            return jsonify({'error': 'Invalid username or password'}), 401
        
        # Check 2FA if enabled
        if user.is_2fa_enabled:
            if not totp_code:
                return jsonify({
                    'error': '2FA code required',
                    'requires_2fa': True
                }), 402  # Custom status for 2FA required
            
            if not user.verify_totp(totp_code):
                return jsonify({'error': 'Invalid 2FA code'}), 401
        
        # Update last login
        user.update_last_login()
        
        # Create tokens
        access_token = create_access_token(
            identity=user.id,
            expires_delta=timedelta(hours=24)
        )
        refresh_token = create_refresh_token(
            identity=user.id,
            expires_delta=timedelta(days=30)
        )
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth.route('/api/auth/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        access_token = create_access_token(
            identity=user.id,
            expires_delta=timedelta(hours=24)
        )
        
        return jsonify({
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth.route('/api/auth/profile', methods=['GET'])
@jwt_required()
def profile():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({'user': user.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth.route('/api/auth/setup-2fa', methods=['POST'])
@jwt_required()
def setup_2fa():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Generate TOTP secret if not exists
        if not user.totp_secret:
            user.generate_totp_secret()
        
        return jsonify({
            'qr_code': user.generate_qr_code(),
            'secret': user.totp_secret,
            'totp_uri': user.get_totp_uri()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth.route('/api/auth/verify-2fa', methods=['POST'])
@jwt_required()
def verify_2fa():
    try:
        data = request.get_json()
        totp_code = data.get('totp_code', '').strip()
        
        if not totp_code:
            return jsonify({'error': 'TOTP code is required'}), 400
        
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        if not user.totp_secret:
            return jsonify({'error': '2FA not set up'}), 400
        
        if user.verify_totp(totp_code):
            user.enable_2fa()
            return jsonify({
                'message': '2FA enabled successfully',
                'user': user.to_dict()
            }), 200
        else:
            return jsonify({'error': 'Invalid 2FA code'}), 401
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth.route('/api/auth/disable-2fa', methods=['POST'])
@jwt_required()
def disable_2fa():
    try:
        data = request.get_json()
        password = data.get('password', '')
        totp_code = data.get('totp_code', '').strip()
        
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Verify password
        if not password or not user.check_password(password):
            return jsonify({'error': 'Invalid password'}), 401
        
        # Verify TOTP if 2FA is enabled
        if user.is_2fa_enabled:
            if not totp_code or not user.verify_totp(totp_code):
                return jsonify({'error': 'Invalid 2FA code'}), 401
        
        user.disable_2fa()
        
        return jsonify({
            'message': '2FA disabled successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Web Routes for testing
@auth.route('/login')
def login_page():
    return render_template('auth/login.html')

@auth.route('/register')
def register_page():
    return render_template('auth/register.html')

@auth.route('/setup-2fa')
def setup_2fa_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('auth/setup_2fa.html')

@auth.route('/web/login', methods=['POST'])
def web_login():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')
    totp_code = request.form.get('totp_code', '').strip()
    
    if not username or not password:
        flash('Username and password are required', 'error')
        return redirect(url_for('auth.login_page'))
    
    user = User.get_by_username(username) or User.get_by_email(username)
    
    if not user or not user.check_password(password):
        flash('Invalid username or password', 'error')
        return redirect(url_for('auth.login_page'))
    
    if user.is_2fa_enabled:
        if not totp_code:
            flash('2FA code is required', 'error')
            return redirect(url_for('auth.login_page'))
        
        if not user.verify_totp(totp_code):
            flash('Invalid 2FA code', 'error')
            return redirect(url_for('auth.login_page'))
    
    user.update_last_login()
    session['user_id'] = user.id
    session['username'] = user.username
    
    flash('Login successful', 'success')
    return redirect(url_for('web.index'))

@auth.route('/web/register', methods=['POST'])
def web_register():
    username = request.form.get('username', '').strip()
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')
    
    if not username or not email or not password:
        flash('All fields are required', 'error')
        return redirect(url_for('auth.register_page'))
    
    if len(username) < 3:
        flash('Username must be at least 3 characters long', 'error')
        return redirect(url_for('auth.register_page'))
    
    if not validate_email(email):
        flash('Invalid email format', 'error')
        return redirect(url_for('auth.register_page'))
    
    is_valid, message = validate_password(password)
    if not is_valid:
        flash(message, 'error')
        return redirect(url_for('auth.register_page'))
    
    if User.get_by_username(username):
        flash('Username already exists', 'error')
        return redirect(url_for('auth.register_page'))
    
    if User.get_by_email(email):
        flash('Email already exists', 'error')
        return redirect(url_for('auth.register_page'))
    
    try:
        user = User.create_user(username, email, password)
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('auth.login_page'))
    except Exception as e:
        flash(f'Error creating account: {str(e)}', 'error')
        return redirect(url_for('auth.register_page'))

@auth.route('/web/logout')
def web_logout():
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('auth.login_page'))