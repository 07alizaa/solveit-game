"""
Question Model - Data Layer
==========================

This module handles all question-related data operations.
Responsible for generating math questions, managing question cache,
and providing question data to the service layer.

This handles question generation and validation for the math game.
"""

import random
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
        Generate a single math question based on difficulty
        
        Args:
            difficulty (str): Difficulty level ('easy', 'medium', 'hard')
        
        Returns:
            dict: Question object with id, problem, choices, and correct answer
        """
        # Get difficulty settings from config
        if difficulty not in config.DIFFICULTY_SETTINGS:
            difficulty = 'easy'  # Default fallback
        
        settings = config.DIFFICULTY_SETTINGS[difficulty]
        min_num = settings['min_number']
        max_num = settings['max_number']
        operations = settings['operations']
        
        # Generate random numbers and operation
        num1 = random.randint(min_num, max_num)
        num2 = random.randint(min_num, max_num)
        operation = random.choice(operations)
        
        # Calculate correct answer based on operation
        correct_answer = self._calculate_answer(num1, num2, operation)
        
        # Ensure positive results for subtraction
        if operation == '-' and correct_answer < 0:
            num1, num2 = num2, num1  # Swap numbers
            correct_answer = num1 - num2
        
        # For multiplication, use smaller numbers to keep answers reasonable
        if operation == '*':
            num1 = random.randint(1, min(20, max_num))
            num2 = random.randint(1, min(20, max_num))
            correct_answer = num1 * num2
        
        # Create question text
        question_text = f"{num1} {operation} {num2} = ?"
        
        # Generate multiple choice options
        choices = self._generate_choices(correct_answer)
        
        # Create unique question ID and cache the answer
        question_id = self.question_id_counter
        self.question_id_counter += 1
        self.questions_cache[question_id] = correct_answer
        
        return {
            "id": question_id,
            "problem": question_text,
            "choices": choices,
            "correct_answer": correct_answer,
            "difficulty": difficulty
        }
    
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