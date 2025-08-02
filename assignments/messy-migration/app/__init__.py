from flask import Flask, jsonify
from app.routes.users import bp as users_bp
import logging
from app.utils.errors import ValidationError, AuthenticationError

def create_app(test_config=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    
    # Default configuration
    app.config.from_mapping(
        DATABASE=None,  # Default to file-based database
        DEBUG=True,  # Enable debug mode to see error messages
        TESTING=False
    )
    
    if test_config is not None:
        # Load the test config if passed in
        app.config.update(test_config)
    
    # Configure logging
    if app.config.get('TESTING'):
        logging.basicConfig(level=logging.DEBUG)
    
    # Register error handlers
    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return {"status": "error", "message": str(error)}, error.status_code

    @app.errorhandler(AuthenticationError)
    def handle_authentication_error(error):
        return jsonify({"status": "error", "message": str(error)}), error.status_code

    @app.errorhandler(Exception)
    def handle_error(error):
        app.logger.error(f'Unhandled error: {str(error)}')
        return jsonify({
            "status": "error",
            "message": "Internal server error"
        }), 500
    
    # Register blueprints
    app.register_blueprint(users_bp)
    
    # Initialize database
    if not app.config.get('TESTING'):  # Skip for tests as we'll initialize in test fixtures
        with app.app_context():
            from app.utils.database import init_db
            init_db()
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5009, debug=True)
