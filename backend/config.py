"""
Configuration for SolveIt Game - Simple Assignment
=================================================
"""

# Flask settings
DEBUG = False  # No debug warnings for assignment
SECRET_KEY = 'solveit-game-assignment-key'

# Server settings
HOST = '0.0.0.0'
PORT = 5000

# CORS settings for React frontend
CORS_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174"
]

# Game settings
QUESTIONS_PER_GAME = 5

# Difficulty configurations
DIFFICULTY_SETTINGS = {
    'easy': {
        'min_number': 1,
        'max_number': 10,
        'operations': ['+'],
        'description': 'Simple addition (1-10)'
    },
    'medium': {
        'min_number': 1,
        'max_number': 50,
        'operations': ['+', '-'],
        'description': 'Addition and subtraction (1-50)'
    },
    'hard': {
        'min_number': 1,
        'max_number': 100,
        'operations': ['+', '-', '*'],
        'description': 'All operations (1-100)'
    }
}

# Validation settings
MIN_USERNAME_LENGTH = 3
MIN_PASSWORD_LENGTH = 6
MAX_USERNAME_LENGTH = 50
MAX_PASSWORD_LENGTH = 100

# MySQL Database settings
DB_HOST = 'localhost'
DB_PORT = 3306
DB_NAME = 'solveit_game'
DB_USER = 'root'
DB_PASSWORD = 'root'
DB_CHARSET = 'utf8mb4'