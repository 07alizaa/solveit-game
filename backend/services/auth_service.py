"""
Authentication Service - Business Logic Layer
===========================================

This module handles all authentication-related business logic.
It acts as an intermediary between the API routes and the data models,
implementing the business rules and validation logic.

In SBA architecture, services contain the core business logic and
coordinate between different models and external systems.

Responsibilities:
- User registration business logic
- User authentication logic
- Input validation and sanitization
- Business rule enforcement
"""

from models.user import user_model
import config

class AuthService:
    """
    Authentication service for handling user registration and login
    
    This service encapsulates all authentication-related business logic,
    making it reusable across different parts of the application
    and keeping the API routes clean and focused.
    """
    
    def __init__(self):
        """Initialize the authentication service"""
        self.user_model = user_model
    
    def register_user(self, username, password):
        """
        Register a new user with validation and business logic
        
        Args:
            username (str): Desired username
            password (str): User password
        
        Returns:
            dict: Response with success status, message, and user data
        """
        try:
            # Sanitize input
            username = self._sanitize_username(username)
            
            # Validate input data
            is_valid, error_message = self._validate_registration_data(username, password)
            if not is_valid:
                return {
                    "success": False,
                    "message": error_message,
                    "error_code": "VALIDATION_ERROR"
                }
            
            # Check business rules
            if self.user_model.user_exists(username):
                return {
                    "success": False,
                    "message": "Username already exists. Please choose a different username.",
                    "error_code": "USER_EXISTS"
                }
            
            # Create user through model
            success, message = self.user_model.create_user(username, password)
            
            if success:
                return {
                    "success": True,
                    "message": "User registered successfully",
                    "username": username,
                    "initial_score": 0
                }
            else:
                return {
                    "success": False,
                    "message": message,
                    "error_code": "CREATION_ERROR"
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": "An unexpected error occurred during registration",
                "error_code": "SERVER_ERROR"
            }
    
    def authenticate_user(self, username, password):
        """
        Authenticate user credentials with business logic
        
        Args:
            username (str): Username to authenticate
            password (str): Password to verify
        
        Returns:
            dict: Response with success status, message, and user data
        """
        try:
            # Sanitize input
            username = self._sanitize_username(username)
            
            # Validate input data
            if not username or not password:
                return {
                    "success": False,
                    "message": "Username and password are required",
                    "error_code": "MISSING_CREDENTIALS"
                }
            
            # Authenticate through model
            success, message = self.user_model.authenticate_user(username, password)
            
            if success:
                # Get user's current score for response
                current_score = self.user_model.get_user_score(username)
                
                return {
                    "success": True,
                    "message": "Authentication successful",
                    "username": username,
                    "current_score": current_score
                }
            else:
                return {
                    "success": False,
                    "message": "Invalid username or password",
                    "error_code": "INVALID_CREDENTIALS"
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": "An unexpected error occurred during authentication",
                "error_code": "SERVER_ERROR"
            }
    
    def get_user_profile(self, username):
        """
        Get user profile information from database
        
        Args:
            username (str): Username to get profile for
        
        Returns:
            dict: User profile data or error
        """
        try:
            username = self._sanitize_username(username)
            
            # Get full profile from database
            profile = self.user_model.get_user_profile(username)
            
            if not profile:
                return {
                    "success": False,
                    "message": "User not found",
                    "error_code": "USER_NOT_FOUND"
                }
            
            return {
                "success": True,
                "username": profile['username'],
                "score": profile['score'],
                "total_score": profile['score'],  # For backward compatibility
                "email": profile['email'],
                "created_at": profile['created_at'].isoformat() if profile['created_at'] else None,
                "games_played": profile['score']  # Simple metric for demo
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": "Error retrieving user profile",
                "error_code": "SERVER_ERROR"
            }
    
    def _validate_registration_data(self, username, password):
        """
        Validate user registration data according to business rules
        
        Args:
            username (str): Username to validate
            password (str): Password to validate
        
        Returns:
            tuple: (is_valid: bool, error_message: str or None)
        """
        # Use model validation with config settings
        return self.user_model.validate_user_data(
            username, 
            password, 
            config.MIN_USERNAME_LENGTH, 
            config.MIN_PASSWORD_LENGTH
        )
    
    def _sanitize_username(self, username):
        """
        Sanitize username input
        
        Args:
            username (str): Raw username input
        
        Returns:
            str: Sanitized username
        """
        if not username:
            return ""
        
        # Remove leading/trailing whitespace and convert to lowercase
        sanitized = username.strip().lower()
        
        # Remove any potentially harmful characters
        sanitized = ''.join(char for char in sanitized if char.isalnum() or char in '_-')
        
        return sanitized
    
    def get_system_stats(self):
        """
        Get authentication system statistics
        
        Returns:
            dict: System statistics
        """
        return {
            "total_users": self.user_model.get_all_users_count(),
            "system_status": "active"
        }

# Create a global instance for the application to use
auth_service = AuthService()