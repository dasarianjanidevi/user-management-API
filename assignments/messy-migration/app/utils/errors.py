class ValidationError(Exception):
    """Custom exception for validation errors."""
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.status_code = status_code
        self.message = message

class AuthenticationError(Exception):
    """Custom exception for authentication errors."""
    def __init__(self, message="Invalid credentials"):
        super().__init__(message)
        self.status_code = 401
        self.message = message
