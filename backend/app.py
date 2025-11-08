"""
SolveIt Game - Flask Backend API (Refactored SBA Architecture)
=============================================================

HOW TO RUN:
1. Install dependencies: pip install flask flask-cors
2. Run the server: python app.py
3. Backend will start at http://localhost:5000
4. Make sure your React frontend is running at http://localhost:5174

SBA ARCHITECTURE LAYERS:
- API Layer: This file (app.py) - Route definitions and HTTP handling
- Service Layer: services/ - Business logic and workflow coordination
- Model Layer: models/ - Data operations and business entities
- Configuration: config.py - Application settings and constants

API ENDPOINTS:
- POST /signup - Register new user
- POST /login - Authenticate user
- GET /questions?difficulty=X - Get math questions by difficulty
- POST /submit-answer - Submit and validate answer
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import config
from services.auth_service import auth_service
from services.game_service import game_service

# Initialize Flask app
app = Flask(__name__)

# Configure Flask app
app.config['DEBUG'] = config.DEBUG
app.config['SECRET_KEY'] = config.SECRET_KEY

# Enable CORS for React frontend
CORS(app, origins=config.CORS_ORIGINS)

# =============================================================================
# API ROUTES - Thin layer that delegates to services
# =============================================================================

@app.route('/signup', methods=['POST'])
def signup():
    """
    Register a new user - API Route
    
    Expected JSON: {"username": string, "password": string}
    Returns JSON: {"success": boolean, "message": string, "username": string}
    """
    try:
        # Get and validate request data
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "No data provided"}), 400
        
        username = data.get('username')
        password = data.get('password')
        
        # Delegate business logic to service layer
        result = auth_service.register_user(username, password)
        
        # Return appropriate HTTP status code
        if result['success']:
            return jsonify(result), 201  # Created
        else:
            status_code = 400 if result.get('error_code') != 'SERVER_ERROR' else 500
            return jsonify(result), status_code
            
    except Exception as e:
        return jsonify({
            "success": False, 
            "message": "Unexpected server error",
            "error_code": "SERVER_ERROR"
        }), 500

@app.route('/login', methods=['POST'])
def login():
    """
    Authenticate user login - API Route
    
    Expected JSON: {"username": string, "password": string}
    Returns JSON: {"success": boolean, "message": string, "username": string}
    """
    try:
        # Get and validate request data
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "No data provided"}), 400
        
        username = data.get('username')
        password = data.get('password')
        
        # Delegate authentication to service layer
        result = auth_service.authenticate_user(username, password)
        
        # Return appropriate HTTP status code
        if result['success']:
            return jsonify(result), 200  # OK
        else:
            status_code = 401 if result.get('error_code') == 'INVALID_CREDENTIALS' else 400
            return jsonify(result), status_code
            
    except Exception as e:
        return jsonify({
            "success": False, 
            "message": "Unexpected server error",
            "error_code": "SERVER_ERROR"
        }), 500

@app.route('/questions', methods=['GET'])
def get_questions():
    """
    Generate math questions based on difficulty - API Route
    
    Query parameter: difficulty=easy|medium|hard
    Returns JSON: {"success": boolean, "questions": [question_objects]}
    """
    try:
        # Get difficulty from query parameters
        difficulty = request.args.get('difficulty', 'easy').lower()
        
        # Optional: Get username for session tracking
        username = request.args.get('username')
        
        # Delegate question generation to service layer
        result = game_service.start_game_session(difficulty, username)
        
        # Return appropriate response
        if result.get('success', True):  # Default to success if not specified
            return jsonify(result), 200
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "message": "Unexpected server error",
            "error_code": "SERVER_ERROR"
        }), 500

@app.route('/submit-answer', methods=['POST'])
def submit_answer():
    """
    Validate submitted answer and update score - API Route
    
    Expected JSON: {"question_id": number, "selected_answer": number, "username": string, "difficulty": string}
    Returns JSON: {"correct": boolean, "correct_answer": number, "new_total_score": number}
    """
    try:
        # Get and validate request data
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "No data provided"}), 400
        
        question_id = data.get('question_id')
        selected_answer = data.get('selected_answer')
        username = data.get('username')  # Optional
        difficulty = data.get('difficulty', 'easy')
        
        # Basic validation
        if question_id is None or selected_answer is None:
            return jsonify({
                "success": False,
                "message": "Question ID and selected answer are required"
            }), 400
        
        # Delegate answer validation to service layer
        result = game_service.submit_answer(question_id, selected_answer, username, difficulty)
        
        # Return appropriate response
        if result.get('success') is not False:  # Default to success if not specified
            return jsonify(result), 200
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "message": "Unexpected server error",
            "error_code": "SERVER_ERROR"
        }), 500

# =============================================================================
# UTILITY AND MONITORING ROUTES
# =============================================================================

@app.route('/', methods=['GET'])
def home():
    """
    Basic home route to test if server is running
    """
    return jsonify({
        "message": "SolveIt Game Backend API is running!",
        "architecture": "Service-Based Architecture (SBA)",
        "layers": {
            "api": "Flask routes (this file)",
            "services": "Business logic layer",
            "models": "Data access layer",
            "config": "Configuration management"
        },
        "endpoints": [
            "POST /signup - Register user",
            "POST /login - Authenticate user", 
            "GET /questions?difficulty=X - Get questions",
            "POST /submit-answer - Validate answer"
        ],
        "frontend_url": "http://localhost:5174"
    })

@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint for monitoring - delegates to services for stats
    """
    try:
        # Get statistics from service layers
        auth_stats = auth_service.get_system_stats()
        game_stats = game_service.get_game_statistics()
        
        return jsonify({
            "status": "healthy",
            "architecture": "SBA",
            "auth_service": auth_stats,
            "game_service": game_stats,
            "config_loaded": True
        })
    except Exception as e:
        return jsonify({
            "status": "degraded",
            "error": "Error retrieving system statistics"
        }), 500

@app.route('/user/<username>', methods=['GET'])
def get_user_profile(username):
    """
    Get user profile and current score - API Route
    
    URL parameter: username - Username to get profile for
    Returns JSON: {"success": boolean, "username": string, "score": number, "profile": object}
    """
    try:
        # Delegate to authentication service
        result = auth_service.get_user_profile(username)
        
        # Return appropriate HTTP status code
        if result['success']:
            return jsonify(result), 200
        else:
            status_code = 404 if result.get('error_code') == 'USER_NOT_FOUND' else 400
            return jsonify(result), status_code
            
    except Exception as e:
        return jsonify({
            "success": False,
            "message": "Unexpected server error",
            "error_code": "SERVER_ERROR"
        }), 500

@app.route('/api/difficulties', methods=['GET'])
def get_difficulties():
    """
    Get available difficulty levels - API Route
    """
    try:
        result = game_service.get_difficulty_info()
        return jsonify(result), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "message": "Error retrieving difficulty information"
        }), 500

# =============================================================================
# ERROR HANDLERS
# =============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors"""
    return jsonify({"error": "Method not allowed"}), 405

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({"error": "Internal server error"}), 500

# =============================================================================
# RUN THE SERVER
# =============================================================================

if __name__ == '__main__':
    print("🚀 SolveIt Game Backend Server")
    print("📍 Server running on http://localhost:{}".format(config.PORT))
    
    # Suppress Flask development server warnings
    import logging
    log = logging.getLogger('werkzeug')
    log.setLevel(logging.ERROR)
    
    # Run Flask server
    app.run(
        debug=config.DEBUG,
        host=config.HOST,
        port=config.PORT,
        threaded=True
    )