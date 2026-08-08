from flask import Blueprint, request, jsonify, session
from Backend.Utils.validators import validate_username, validate_password
from Backend.Services.auth_services import AuthService

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    
    # Validate input
    valid, error = validate_username(username)
    if not valid:
        return jsonify({'error': error}), 400
    
    valid, error = validate_password(password)
    if not valid:
        return jsonify({'error': error}), 400
    
    # Register user
    user, error = AuthService.register_user(username, password)
    if error:
        return jsonify({'error': error}), 400
    
    # Set session
    session['user_id'] = user.id
    session['username'] = user.username
    session['is_admin'] = user.is_admin
    
    return jsonify({
        'message': 'Registration successful',
        'user': user.to_dict()
    })

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    
    # Login user
    user, error = AuthService.login_user(username, password)
    if error:
        return jsonify({'error': error}), 401
    
    # Set session
    session['user_id'] = user.id
    session['username'] = user.username
    session['is_admin'] = user.is_admin
    
    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict()
    })

@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out'})

@auth_bp.route('/current_user', methods=['GET'])
def current_user():
    if 'user_id' in session:
        from Backend.Services.auth_services import AuthService
        user = AuthService.get_user_by_id(session['user_id'])
        if user:
            return jsonify(user.to_dict())
    return jsonify({'error': 'Not logged in'}), 401