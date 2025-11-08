"""
User Model - Data Layer with MySQL Database
==========================================

This module handles all user-related data operations using MySQL database.
Implements the data layer of SBA architecture with proper database operations.

Responsibilities:
- User data storage and retrieval from MySQL database
- User validation
- Password hashing and verification using werkzeug.security
- Database connection management through database.py
"""

from werkzeug.security import generate_password_hash, check_password_hash
from database import db_manager

class UserModel:
    """
    User model class for managing user data and operations with MySQL database
    
    This class handles all user-related database operations including:
    - User registration with password hashing
    - User authentication with password verification
    - Score management and updates
    - Data validation and sanitization
    """
    
    def __init__(self):
        """Initialize the user model with MySQL database connection"""
        self.db = db_manager
    
    def create_user(self, username, password, email=None):
        """
        Create a new user account in MySQL database
        
        Args:
            username (str): Unique username
            password (str): User password (will be hashed)
            email (str): Optional email address
        
        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            # Check if user already exists
            if self.user_exists(username):
                return False, "Username already exists"
            
            # Hash the password using werkzeug.security
            hashed_password = generate_password_hash(password)
            
            # Insert user into database
            query = """
            INSERT INTO users (username, password, email, score)
            VALUES (%s, %s, %s, %s)
            """
            
            params = (username, hashed_password, email, 0)
            self.db.execute_query(query, params)
            
            return True, "User created successfully"
            
        except Exception as e:
            return False, f"Error creating user: {str(e)}"
    
    def authenticate_user(self, username, password):
        """
        Authenticate user credentials against MySQL database
        
        Args:
            username (str): Username to authenticate
            password (str): Password to verify
        
        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            # Get user from database
            query = "SELECT password FROM users WHERE username = %s"
            results = self.db.execute_query(query, (username,), fetch=True)
            
            if not results:
                return False, "Invalid username or password"
            
            # Verify password using werkzeug.security
            stored_password_hash = results[0]['password']
            if check_password_hash(stored_password_hash, password):
                return True, "Authentication successful"
            else:
                return False, "Invalid username or password"
                
        except Exception as e:
            return False, f"Error during authentication: {str(e)}"
    
    def user_exists(self, username):
        """
        Check if a username already exists in MySQL database
        
        Args:
            username (str): Username to check
        
        Returns:
            bool: True if user exists, False otherwise
        """
        try:
            query = "SELECT COUNT(*) as count FROM users WHERE username = %s"
            results = self.db.execute_query(query, (username,), fetch=True)
            return results[0]['count'] > 0
        except Exception as e:
            print(f"Error checking if user exists: {e}")
            return False
    
    def get_user_score(self, username):
        """
        Get the current score for a user from MySQL database
        
        Args:
            username (str): Username to get score for
        
        Returns:
            int: User's current score, 0 if user doesn't exist
        """
        try:
            query = "SELECT score FROM users WHERE username = %s"
            results = self.db.execute_query(query, (username,), fetch=True)
            
            if results:
                return results[0]['score']
            return 0
            
        except Exception as e:
            print(f"Error getting user score: {e}")
            return 0
    
    def update_user_score(self, username, points_to_add=1):
        """
        Update user's score by adding points in MySQL database
        
        Args:
            username (str): Username to update score for
            points_to_add (int): Points to add to the score
        
        Returns:
            int: New total score
        """
        try:
            # Update score in database
            update_query = "UPDATE users SET score = score + %s WHERE username = %s"
            self.db.execute_query(update_query, (points_to_add, username))
            
            # Get updated score
            return self.get_user_score(username)
            
        except Exception as e:
            print(f"Error updating user score: {e}")
            return 0
    
    def get_all_users_count(self):
        """
        Get the total number of registered users from MySQL database
        
        Returns:
            int: Number of registered users
        """
        try:
            query = "SELECT COUNT(*) as count FROM users"
            results = self.db.execute_query(query, fetch=True)
            return results[0]['count'] if results else 0
        except Exception as e:
            print(f"Error getting user count: {e}")
            return 0
    
    def get_user_profile(self, username):
        """
        Get complete user profile information from MySQL database
        
        Args:
            username (str): Username to get profile for
        
        Returns:
            dict: User profile data or None if not found
        """
        try:
            query = """
            SELECT id, username, email, score, created_at, updated_at 
            FROM users WHERE username = %s
            """
            results = self.db.execute_query(query, (username,), fetch=True)
            
            if results:
                return results[0]
            return None
            
        except Exception as e:
            print(f"Error getting user profile: {e}")
            return None
    
    def validate_user_data(self, username, password, min_username_len=3, min_password_len=6):
        """
        Validate user registration data
        
        Args:
            username (str): Username to validate
            password (str): Password to validate
            min_username_len (int): Minimum username length
            min_password_len (int): Minimum password length
        
        Returns:
            tuple: (is_valid: bool, error_message: str or None)
        """
        # Check username
        if not username or not username.strip():
            return False, "Username is required"
        
        username = username.strip()
        if len(username) < min_username_len:
            return False, f"Username must be at least {min_username_len} characters long"
        
        # Check password
        if not password:
            return False, "Password is required"
        
        if len(password) < min_password_len:
            return False, f"Password must be at least {min_password_len} characters long"
        
        return True, None

# Create a global instance for the application to use
# In a larger application, this might be managed by a dependency injection container
user_model = UserModel()