"""
Question Model - Data Layer with Banana API Integration
=====================================================

This module handles all question-related data operations using the Banana API.
Responsible for fetching math questions from external API, managing question cache,
and providing question data to the service layer.

EXTERNAL API INTEGRATION:
- Banana API: http://marcconrad.com/uob/banana/api.php
- Created by Marc Conrad, University of Bedfordshire
- Returns math problems as images with numerical solutions
- Used as per assignment requirements for demonstrating interoperability
- Fallback system implemented for reliability when API is unavailable

API REFERENCE:
- Documentation: https://marcconrad.com/uob/banana/doc.php
- Example usage provided in assignment materials
- JSON format: {"question": "image_url", "solution": number}
"""

import random
import requests
import config

class QuestionModel:
    """
    Question model class for managing math questions and answers
    
    Generates questions based on difficulty levels and manages
    question cache for answer validation.
    """
    
    def __init__(self):
        """Initialize the question model"""
        self.questions_cache = {}  # {question_id: correct_answer}
        self.question_id_counter = 1
    
    def generate_question(self, difficulty='easy'):
        """
        Generate a single math question using Banana API
        
        Args:
            difficulty (str): Difficulty level (kept for compatibility but API controls difficulty)
        
        Returns:
            dict: Question object with id, problem image URL, choices, and correct answer
        """
        try:
            # Fetch question from Banana API
            # API Documentation: http://marcconrad.com/uob/banana/doc.php
            api_url = "http://marcconrad.com/uob/banana/api.php?out=json"
            
            response = requests.get(api_url, timeout=10)
            response.raise_for_status()  # Raise exception for HTTP errors
            
            api_data = response.json()
            
            # Extract data from API response
            question_image_url = api_data.get("question", "")
            correct_answer = int(api_data.get("solution", 0))
            
            # Generate multiple choice options around the correct answer
            choices = self._generate_choices(correct_answer)
            
            # Create unique question ID and cache the answer
            question_id = self.question_id_counter
            self.question_id_counter += 1
            self.questions_cache[question_id] = correct_answer
            
            return {
                "id": question_id,
                "problem": question_image_url,  # Image URL from Banana API
                "choices": choices,
                "correct_answer": correct_answer,
                "difficulty": difficulty,
                "source": "banana_api"  # Mark as external API source
            }
            
        except requests.RequestException as e:
            # Fallback to local generation if API fails
            print(f"Banana API error: {e}. Using fallback question generation.")
            return self._generate_fallback_question(difficulty)
        
        except (KeyError, ValueError, TypeError) as e:
            # Handle API response parsing errors
            print(f"Banana API response error: {e}. Using fallback question generation.")
            return self._generate_fallback_question(difficulty)
    
    def generate_question_set(self, difficulty='easy', count=None):
        """
        Generate a set of questions for a game session
        
        Args:
            difficulty (str): Difficulty level
            count (int): Number of questions to generate (uses config default if None)
        
        Returns:
            list: List of question objects
        """
        if count is None:
            count = config.QUESTIONS_PER_GAME
        
        questions = []
        for _ in range(count):
            question = self.generate_question(difficulty)
            questions.append(question)
        
        return questions
    
    def validate_answer(self, question_id, selected_answer):
        """
        Validate a submitted answer against the correct answer
        
        Args:
            question_id (int): ID of the question being answered
            selected_answer (int): The answer selected by the user
        
        Returns:
            tuple: (is_correct: bool, correct_answer: int or None)
        """
        if question_id not in self.questions_cache:
            return False, None
        
        correct_answer = self.questions_cache[question_id]
        is_correct = (selected_answer == correct_answer)
        
        return is_correct, correct_answer
    
    def get_cached_questions_count(self):
        """
        Get the number of questions currently in cache
        
        Returns:
            int: Number of cached questions
        """
        return len(self.questions_cache)
    
    def clear_cache(self):
        """Clear the questions cache (useful for testing or memory management)"""
        self.questions_cache.clear()
        self.question_id_counter = 1
    
    def _generate_fallback_question(self, difficulty='easy'):
        """
        Generate a fallback question when Banana API is unavailable
        
        Args:
            difficulty (str): Difficulty level
        
        Returns:
            dict: Locally generated question object
        """
        # Get difficulty settings from config
        if difficulty not in config.DIFFICULTY_SETTINGS:
            difficulty = 'easy'
        
        settings = config.DIFFICULTY_SETTINGS[difficulty]
        min_num = settings['min_number']
        max_num = settings['max_number']
        operations = settings['operations']
        
        # Generate random numbers and operation
        num1 = random.randint(min_num, max_num)
        num2 = random.randint(min_num, max_num)
        operation = random.choice(operations)
        
        # Calculate correct answer
        correct_answer = self._calculate_answer(num1, num2, operation)
        
        # Ensure positive results for subtraction
        if operation == '-' and correct_answer < 0:
            num1, num2 = num2, num1
            correct_answer = num1 - num2
        
        # Create question text (fallback format)
        question_text = f"{num1} {operation} {num2} = ?"
        
        # Generate choices
        choices = self._generate_choices(correct_answer)
        
        # Create question with fallback indicator
        question_id = self.question_id_counter
        self.question_id_counter += 1
        self.questions_cache[question_id] = correct_answer
        
        return {
            "id": question_id,
            "problem": question_text,  # Text fallback instead of image
            "choices": choices,
            "correct_answer": correct_answer,
            "difficulty": difficulty,
            "source": "local_fallback"
        }
    
    def _calculate_answer(self, num1, num2, operation):
        """
        Calculate the correct answer for a math problem
        
        Args:
            num1 (int): First number
            num2 (int): Second number
            operation (str): Math operation (+, -, *)
        
        Returns:
            int: Correct answer
        """
        if operation == '+':
            return num1 + num2
        elif operation == '-':
            return num1 - num2
        elif operation == '*':
            return num1 * num2
        else:
            return num1 + num2  # Default to addition
    
    def _generate_choices(self, correct_answer):
        """
        Generate multiple choice options including the correct answer
        
        Args:
            correct_answer (int): The correct answer
        
        Returns:
            list: List of 4 answer choices (including correct one)
        """
        choices = [correct_answer]
        
        # Generate 3 wrong answers
        for _ in range(3):
            # Generate wrong answers within reasonable range
            if correct_answer <= 20:
                # For small answers, vary by ±1 to ±10
                wrong_answer = correct_answer + random.randint(-10, 10)
            else:
                # For larger answers, vary by a larger range
                variation = max(10, int(correct_answer * 0.3))
                wrong_answer = correct_answer + random.randint(-variation, variation)
            
            # Ensure wrong answer is positive and not duplicate
            attempts = 0
            while (wrong_answer <= 0 or wrong_answer in choices) and attempts < 20:
                if correct_answer <= 20:
                    wrong_answer = correct_answer + random.randint(-10, 10)
                else:
                    variation = max(10, int(correct_answer * 0.3))
                    wrong_answer = correct_answer + random.randint(-variation, variation)
                attempts += 1
            
            # If we couldn't generate a unique positive number, use a fallback
            if wrong_answer <= 0 or wrong_answer in choices:
                wrong_answer = correct_answer + len(choices) * 5
            
            choices.append(wrong_answer)
        
        # Shuffle choices so correct answer is not always first
        random.shuffle(choices)
        
        return choices
    
    def get_difficulty_info(self):
        """
        Get information about available difficulty levels
        
        Returns:
            dict: Difficulty settings from config
        """
        return config.DIFFICULTY_SETTINGS

# Create a global instance for the application to use
question_model = QuestionModel()