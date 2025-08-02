from flask import Blueprint, jsonify, request, current_app
from app.models.user import User
from app.utils.validation import validate_user_input
from app.utils.errors import ValidationError, AuthenticationError
from typing import Dict, Any
import sqlite3

bp = Blueprint('users', __name__)

@bp.errorhandler(ValidationError)
def handle_validation_error(error):
    return jsonify({"status": "error", "message": str(error)}), error.status_code

@bp.errorhandler(AuthenticationError)
def handle_authentication_error(error):
    return jsonify({"status": "error", "message": str(error)}), error.status_code

@bp.errorhandler(sqlite3.IntegrityError)
def handle_integrity_error(error):
    return jsonify({"status": "error", "message": "A user with this email already exists"}), 400

@bp.route('/')
def home():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "message": "User Management System"})

@bp.route('/users', methods=['GET'])
def get_all_users():
    """Get all users endpoint."""
    try:
        users = User.get_all()
        return jsonify({"status": "success", "users": users})
    except Exception as e:
        current_app.logger.error(f"Error getting users: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error"}), 500

@bp.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id: int):
    """Get specific user endpoint."""
    try:
        user = User.get_by_id(user_id)
        if user:
            return jsonify({"status": "success", "user": user})
        return jsonify({"status": "error", "message": "User not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@bp.route('/users', methods=['POST'])
def create_user():
    """Create new user endpoint."""
    if not request.is_json:
        return jsonify({"status": "error", "message": "Content-Type must be application/json"}), 400
    data = request.get_json()
    if not data:
        return jsonify({"status": "error", "message": "Invalid JSON data"}), 400
    validate_user_input(data, ['name', 'email', 'password'])
    try:
        user_id = User.create(data['name'], data['email'], data['password'])
        return jsonify({
            "status": "success", 
            "message": "User created successfully",
            "user_id": user_id
        }), 201
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@bp.route('/user/<int:user_id>', methods=['PUT'])
def update_user(user_id: int):
    """Update user endpoint."""
    try:
        data: Dict[str, Any] = request.get_json()
        validate_user_input(data, ['name', 'email'])
        
        if User.update(user_id, data['name'], data['email']):
            return jsonify({"status": "success", "message": "User updated successfully"})
        return jsonify({"status": "error", "message": "User not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@bp.route('/user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id: int):
    """Delete user endpoint."""
    try:
        if User.delete(user_id):
            return jsonify({"status": "success", "message": "User deleted successfully"})
        return jsonify({"status": "error", "message": "User not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@bp.route('/search', methods=['GET'])
def search_users():
    """Search users by name endpoint."""
    try:
        name = request.args.get('name')
        if not name:
            return jsonify({"status": "error", "message": "Name parameter is required"}), 400
        
        users = User.search_by_name(name)
        return jsonify({"status": "success", "users": users})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@bp.route('/login', methods=['POST'])
def login():
    """User login endpoint."""
    from app.utils.errors import ValidationError, AuthenticationError
    
    try:
        if not request.is_json:
            raise ValidationError("Content-Type must be application/json")
            
        data = request.get_json()
        if not data:
            raise ValidationError("Invalid JSON data")
            
        validate_user_input(data, ['email', 'password'])
        result = User.authenticate(data['email'], data['password'])
        return jsonify({"status": "success", "user_id": result['user_id']})
        
    except AuthenticationError as e:
        return jsonify({"status": "error", "message": str(e)}), e.status_code
    except ValidationError as e:
        return jsonify({"status": "error", "message": str(e)}), e.status_code
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
