import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import QuestionCard from '../components/QuestionCard.jsx'

/*
  Game.jsx - Main game page
  - Allows user to select difficulty (easy, medium, hard)
  - Fetches math questions from backend API
  - Displays questions using QuestionCard component
  - Tracks score and game progress
  - Submits answers to backend for validation
*/
export default function Game() {
  const [difficulty, setDifficulty] = useState('easy')
  const [gameStarted, setGameStarted] = useState(false)
  const [questions, setQuestions] = useState([])
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0)
  const [score, setScore] = useState(0)
  const [loading, setLoading] = useState(false)
  const [gameComplete, setGameComplete] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  // Check if user is authenticated
  useEffect(() => {
    const userData = localStorage.getItem('solveit_user')
    if (!userData) {
      navigate('/login')
    }
  }, [navigate])

  // Start game by fetching questions from backend
  const startGame = async () => {
    setLoading(true)
    setError('')
    
    try {
      const response = await fetch(`http://localhost:5000/questions?difficulty=${difficulty}`)
      
      if (!response.ok) {
        throw new Error('Failed to fetch questions')
      }
      
      const data = await response.json()
      console.log('Fetched questions:', data.questions) // Debug log
      setQuestions(data.questions || [])
      setGameStarted(true)
      setCurrentQuestionIndex(0)
      setScore(0)
      setGameComplete(false)
      
    } catch (err) {
      setError('Could not start game. Please try again.')
      console.error('Error starting game:', err)
    } finally {
      setLoading(false)
    }
  }

  // Handle answer submission
  const handleAnswerSubmit = async (selectedAnswer) => {
    const currentQuestion = questions[currentQuestionIndex]
    const userData = localStorage.getItem('solveit_user')
    
    try {
      // Submit answer to backend for validation
      const response = await fetch('http://localhost:5000/submit-answer', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question_id: currentQuestion.id,
          selected_answer: selectedAnswer,
          username: userData, // Add username for score tracking
          difficulty: difficulty
        }),
      })
      
      const result = await response.json()
      
      // Update score if answer is correct
      if (result.correct) {
        setScore(prevScore => prevScore + 1) // Use functional update for better state management
      }
      
      // Show brief feedback then move to next question
      setTimeout(() => {
        if (currentQuestionIndex + 1 < questions.length) {
          setCurrentQuestionIndex(currentQuestionIndex + 1)
        } else {
          setGameComplete(true)
        }
      }, 800) // Small delay to show the submitted state
      
    } catch (err) {
      console.error('Error submitting answer:', err)
      // Continue game even if submission fails
      if (currentQuestionIndex + 1 < questions.length) {
        setCurrentQuestionIndex(currentQuestionIndex + 1)
      } else {
        setGameComplete(true)
      }
    }
  }

  // Reset game
  const resetGame = () => {
    setGameStarted(false)
    setGameComplete(false)
    setQuestions([])
    setCurrentQuestionIndex(0)
    setScore(0)
    setError('')
  }

  // Go back to home
  const goHome = () => {
    navigate('/home')
  }

  return (
    <div className="min-h-screen px-4 py-8">
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="flex justify-between items-center mb-8">
          <h1 className="text-3xl font-bold text-blue-400">SolveIt Game</h1>
          <button
            onClick={goHome}
            className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded"
          >
            Back to Home
          </button>
        </div>

        {error && (
          <div className="bg-red-600 text-white p-3 rounded mb-4">
            {error}
          </div>
        )}

        {/* Game not started - Difficulty selection */}
        {!gameStarted && !gameComplete && (
          <div className="bg-gray-800 rounded-lg p-6">
            <h2 className="text-2xl font-bold mb-6 text-white">Choose Difficulty</h2>
            
            <div className="space-y-4 mb-6">
              <label className="flex items-center space-x-3 cursor-pointer">
                <input
                  type="radio"
                  name="difficulty"
                  value="easy"
                  checked={difficulty === 'easy'}
                  onChange={(e) => setDifficulty(e.target.value)}
                  className="w-4 h-4 text-blue-600"
                />
                <span className="text-white">
                  <strong>Easy</strong> - Simple addition and subtraction (1-50)
                </span>
              </label>
              
              <label className="flex items-center space-x-3 cursor-pointer">
                <input
                  type="radio"
                  name="difficulty"
                  value="medium"
                  checked={difficulty === 'medium'}
                  onChange={(e) => setDifficulty(e.target.value)}
                  className="w-4 h-4 text-blue-600"
                />
                <span className="text-white">
                  <strong>Medium</strong> - All operations with larger numbers (1-100)
                </span>
              </label>
              
              <label className="flex items-center space-x-3 cursor-pointer">
                <input
                  type="radio"
                  name="difficulty"
                  value="hard"
                  checked={difficulty === 'hard'}
                  onChange={(e) => setDifficulty(e.target.value)}
                  className="w-4 h-4 text-blue-600"
                />
                <span className="text-white">
                  <strong>Hard</strong> - Complex operations with decimals (1-500)
                </span>
              </label>
            </div>
            
            <button
              onClick={startGame}
              disabled={loading}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 px-6 rounded-lg disabled:opacity-50"
            >
              {loading ? 'Loading Questions...' : 'Start Game'}
            </button>
          </div>
        )}

        {/* Game in progress */}
        {gameStarted && !gameComplete && questions.length > 0 && (
          <div className="space-y-6">
            {/* Progress bar */}
            <div className="bg-gray-800 rounded-lg p-4">
              <div className="flex justify-between text-white mb-2">
                <span>Question {currentQuestionIndex + 1} of {questions.length}</span>
                <span>Score: {score}/{questions.length}</span>
              </div>
              <div className="w-full bg-gray-700 rounded-full h-2">
                <div
                  className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${((currentQuestionIndex + 1) / questions.length) * 100}%` }}
                ></div>
              </div>
            </div>

            {/* Current question */}
            <QuestionCard
              question={questions[currentQuestionIndex]}
              onAnswerSubmit={handleAnswerSubmit}
              questionNumber={currentQuestionIndex + 1}
            />
          </div>
        )}

        {/* Game complete */}
        {gameComplete && (
          <div className="bg-gray-800 rounded-lg p-6 text-center">
            <h2 className="text-3xl font-bold mb-4 text-green-400">Game Complete! 🎉</h2>
            <div className="text-2xl mb-6 text-white">
              Final Score: {score}/{questions.length}
              {score === questions.length && (
                <div className="text-yellow-400 mt-2">Perfect Score! 🌟</div>
              )}
            </div>
            
            <div className="space-x-4">
              <button
                onClick={resetGame}
                className="bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-6 rounded"
              >
                Play Again
              </button>
              <button
                onClick={goHome}
                className="bg-gray-600 hover:bg-gray-700 text-white font-bold py-2 px-6 rounded"
              >
                Back to Home
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}