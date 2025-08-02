from typing import Optional, List, Dict, Any
from app.utils.database import execute_query, execute_single_query
from app.utils.password import hash_password, verify_password
from app.utils.errors import ValidationError, AuthenticationError
from sqlite3 import IntegrityError
from flask import current_app

class User:
    def __init__(self, id: int, name: str, email: str, password: str):
        self.id = id
        self.name = name
        self.email = email
        self.password = password

    @staticmethod
    def get_all() -> List[Dict[str, Any]]:
        """Get all users."""
        try:
            query = "SELECT id, name, email FROM users"
            users = execute_query(query)
            return [dict(user) for user in users]
        except Exception as e:
            current_app.logger.error(f"Error getting all users: {str(e)}")
            raise

    @staticmethod
    def get_by_id(user_id: int) -> Optional[Dict[str, Any]]:
        """Get user by ID."""
        try:
            query = "SELECT id, name, email FROM users WHERE id = ?"
            user = execute_single_query(query, (user_id,))
            return dict(user) if user else None
        except Exception as e:
            current_app.logger.error(f"Error getting user by id {user_id}: {str(e)}")
            raise

    @staticmethod
    def create(name: str, email: str, password: str) -> int:
        """Create a new user."""
        try:
            hashed_password = hash_password(password)
            query = "INSERT INTO users (name, email, password) VALUES (?, ?, ?)"
            execute_query(query, (name, email, hashed_password))
            result = execute_single_query("SELECT last_insert_rowid()")
            return result[0] if result else None
        except IntegrityError:
            raise ValidationError("A user with this email already exists")
        except Exception as e:
            current_app.logger.error(f"Error creating user: {str(e)}")
            raise

    @staticmethod
    def update(user_id: int, name: str, email: str) -> bool:
        """Update user information."""
        try:
            query = "UPDATE users SET name = ?, email = ? WHERE id = ?"
            execute_query(query, (name, email, user_id))
            return True
        except IntegrityError:
            raise ValidationError("A user with this email already exists")
        except Exception as e:
            current_app.logger.error(f"Error updating user {user_id}: {str(e)}")
            raise

    @staticmethod
    def delete(user_id: int) -> bool:
        """Delete a user."""
        try:
            query = "DELETE FROM users WHERE id = ?"
            execute_query(query, (user_id,))
            return True
        except Exception as e:
            current_app.logger.error(f"Error deleting user {user_id}: {str(e)}")
            raise

    @staticmethod
    def search_by_name(name: str) -> List[Dict[str, Any]]:
        """Search users by name."""
        try:
            query = "SELECT id, name, email FROM users WHERE name LIKE ?"
            users = execute_query(query, (f"%{name}%",))
            return [dict(user) for user in users]
        except Exception as e:
            current_app.logger.error(f"Error searching users by name {name}: {str(e)}")
            raise

    @staticmethod
    def authenticate(email: str, password: str) -> Dict[str, Any]:
        """Authenticate a user."""
        try:
            query = "SELECT id, password FROM users WHERE email = ?"
            user = execute_single_query(query, (email,))
            
            if user and verify_password(user['password'], password):
                return {'user_id': user['id']}
            raise AuthenticationError("Invalid email or password")
        except AuthenticationError:
            raise
        except Exception as e:
            current_app.logger.error(f"Error authenticating user {email}: {str(e)}")
            raise
