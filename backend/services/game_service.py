"""
Game Service - Business Logic Layer
==================================

This module handles all game-related business logic including
question generation, answer validation, scoring, and game session management.

In SBA architecture, this service coordinates between the question model
and user model to implement the core game functionality.

Responsibilities:
- Game session management
- Question generation based on difficulty
- Answer validation and scoring
- Game statistics and progress tracking
"""

from models.question import question_model
from models.user import user_model
import config

class GameService:
    """
    Game service for managing game sessions and logic
    
    This service encapsulates all game-related business logic,
    including question generation, answer validation, and scoring.
    """
    
    def __init__(self):
        """Initialize the game service"""
        self.question_model = question_model
        self.user_model = user_model
    
    def start_game_session(self, difficulty='easy', username=None):
        """
        Start a new game session by generating questions
        
        Args:
            difficulty (str): Game difficulty level
            username (str): Optional username for tracking
        
        Returns:
            dict: Game session data with questions
        """
        try:
            # Validate difficulty level
            if not self._is_valid_difficulty(difficulty):
                return {
                    "success": False,
                    "message": f"Invalid difficulty level. Must be one of: {list(config.DIFFICULTY_SETTINGS.keys())}",
                    "error_code": "INVALID_DIFFICULTY"
                }
            
            # Generate questions for the game
            questions = self.question_model.generate_question_set(
                difficulty=difficulty,
                count=config.QUESTIONS_PER_GAME
            )
            
            # Remove correct_answer from questions sent to frontend for security
            client_questions = []
            for question in questions:
                client_question = {
                    "id": question["id"],
                    "problem": question["problem"],
                    "choices": question["choices"]
                }
                client_questions.append(client_question)
            
            return {
                "success": True,
                "questions": client_questions,
                "difficulty": difficulty,
                "total_questions": len(client_questions),
                "username": username
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": "Error generating game questions",
                "error_code": "GENERATION_ERROR"
            }
    
    def submit_answer(self, question_id, selected_answer, username=None, difficulty='easy'):
        """
        Validate submitted answer and update user score
        
        Args:
            question_id (int): ID of the question being answered
            selected_answer (int): Answer selected by the user
            username (str): Optional username for score tracking
            difficulty (str): Difficulty level for potential bonus scoring
        
        Returns:
            dict: Answer validation result with score information
        """
        try:
            # Validate the answer
            is_correct, correct_answer = self.question_model.validate_answer(
                question_id, selected_answer
            )
            
            # Handle case where question_id is not found
            if correct_answer is None:
                return {
                    "success": False,
                    "message": "Invalid question ID or question has expired",
                    "error_code": "INVALID_QUESTION"
                }
            
            # Initialize response data
            response = {
                "correct": is_correct,
                "correct_answer": correct_answer,
                "selected_answer": selected_answer,
                "question_id": question_id
            }
            
            # Update user score if username is provided and answer is correct
            if username and is_correct:
                # Calculate points based on difficulty
                points = self._calculate_points(difficulty)
                new_score = self.user_model.update_user_score(username, points)
                response["new_total_score"] = new_score
                response["points_earned"] = points
            elif username:
                # Get current score even if answer was wrong
                current_score = self.user_model.get_user_score(username)
                response["new_total_score"] = current_score
                response["points_earned"] = 0
            
            return response
            
        except Exception as e:
            return {
                "success": False,
                "message": "Error processing answer submission",
                "error_code": "SUBMISSION_ERROR"
            }
    
    def get_game_statistics(self, username=None):
        """
        Get game statistics for a user or system-wide
        
        Args:
            username (str): Optional username for user-specific stats
        
        Returns:
            dict: Game statistics
        """
        try:
            if username:
                # User-specific statistics
                if not self.user_model.user_exists(username):
                    return {
                        "success": False,
                        "message": "User not found",
                        "error_code": "USER_NOT_FOUND"
                    }
                
                score = self.user_model.get_user_score(username)
                return {
                    "success": True,
                    "username": username,
                    "total_score": score,
                    "games_played": max(1, score // config.QUESTIONS_PER_GAME),  # Estimate
                    "average_score": score / max(1, score // config.QUESTIONS_PER_GAME)
                }
            else:
                # System-wide statistics
                total_users = self.user_model.get_all_users_count()
                cached_questions = self.question_model.get_cached_questions_count()
                
                return {
                    "success": True,
                    "total_users": total_users,
                    "cached_questions": cached_questions,
                    "available_difficulties": list(config.DIFFICULTY_SETTINGS.keys()),
                    "questions_per_game": config.QUESTIONS_PER_GAME
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": "Error retrieving game statistics",
                "error_code": "STATS_ERROR"
            }
    
    def get_difficulty_info(self):
        """
        Get information about available difficulty levels
        
        Returns:
            dict: Difficulty level information
        """
        try:
            difficulty_info = self.question_model.get_difficulty_info()
            
            return {
                "success": True,
                "difficulties": difficulty_info,
                "default_difficulty": "easy"
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": "Error retrieving difficulty information",
                "error_code": "INFO_ERROR"
            }
    
    def _is_valid_difficulty(self, difficulty):
        """
        Validate if the provided difficulty level is supported
        
        Args:
            difficulty (str): Difficulty level to validate
        
        Returns:
            bool: True if valid, False otherwise
        """
        return difficulty in config.DIFFICULTY_SETTINGS
    
    def _calculate_points(self, difficulty):
        """
        Calculate points earned based on difficulty level
        
        Args:
            difficulty (str): Difficulty level
        
        Returns:
            int: Points to award
        """
        points_map = {
            'easy': 1,
            'medium': 2,
            'hard': 3
        }
        
        return points_map.get(difficulty, 1)
    
    def clear_game_cache(self):
        """
        Clear the game question cache (useful for testing or maintenance)
        
        Returns:
            dict: Operation result
        """
        try:
            self.question_model.clear_cache()
            return {
                "success": True,
                "message": "Game cache cleared successfully"
            }
        except Exception as e:
            return {
                "success": False,
                "message": "Error clearing game cache",
                "error_code": "CACHE_ERROR"
            }

# Create a global instance for the application to use
game_service = GameService()