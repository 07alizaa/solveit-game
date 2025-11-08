import React, { useState } from 'react'

/*
  QuestionCard.jsx - Reusable component for displaying math questions
  - Shows the math problem clearly
  - Displays multiple choice answers as buttons
  - Handles answer selection and submission
  - Provides visual feedback for user interaction
*/
export default function QuestionCard({ question, onAnswerSubmit, questionNumber }) {
  const [selectedAnswer, setSelectedAnswer] = useState(null)
  const [submitted, setSubmitted] = useState(false)

  // Handle answer selection
  const handleAnswerSelect = (answer) => {
    if (!submitted) {
      setSelectedAnswer(answer)
    }
  }

  // Handle answer submission
  const handleSubmit = () => {
    if (selectedAnswer !== null && !submitted) {
      setSubmitted(true)
      onAnswerSubmit(selectedAnswer)
      
      // Reset for next question (shorter delay for better UX)
      setTimeout(() => {
        setSelectedAnswer(null)
        setSubmitted(false)
      }, 500)  // Reduced from 1000ms to 500ms
    }
  }

  if (!question) {
    return (
      <div className="bg-gray-800 rounded-lg p-6 text-center">
        <div className="text-white">Loading question...</div>
      </div>
    )
  }

  return (
    <div className="bg-gray-800 rounded-lg p-6">
      {/* Question header */}
      <div className="text-center mb-6">
        <h3 className="text-lg text-gray-300 mb-2">Question {questionNumber}</h3>
        <div className="bg-gray-700 rounded-lg p-4">
          {/* Check if problem is an image URL (from Banana API) or text (fallback) */}
          {question.problem && question.problem.startsWith('http') ? (
            <div className="question-image-container bg-white rounded-lg p-4 inline-block">
              <img 
                src={question.problem} 
                alt="Math problem from Banana API"
                className="mx-auto block rounded-lg shadow-lg"
                style={{ 
                  maxHeight: '150px',
                  maxWidth: '300px',
                  imageRendering: 'crisp-edges',
                  filter: 'contrast(1.1) brightness(1.05)'
                }}
                onError={(e) => {
                  e.target.style.display = 'none';
                  e.target.nextSibling.style.display = 'block';
                }}
              />
              <div 
                className="text-2xl font-bold text-gray-800 fallback-text mt-2" 
                style={{ display: 'none' }}
              >
                Math Problem (Image failed to load)
              </div>
              <p className="text-xs text-gray-500 mt-2">Question from Banana API</p>
            </div>
          ) : (
            <div className="text-3xl font-bold text-white">
              {question.problem || `Math Problem`}
            </div>
          )}
        </div>
      </div>

      {/* Answer choices */}
      <div className="grid grid-cols-2 gap-3 mb-6">
        {question.choices && question.choices.map((choice, index) => (
          <button
            key={index}
            onClick={() => handleAnswerSelect(choice)}
            disabled={submitted}
            className={`
              p-4 rounded-lg font-semibold text-lg transition-all duration-200
              ${selectedAnswer === choice 
                ? 'bg-blue-600 text-white border-2 border-blue-400' 
                : 'bg-gray-700 text-gray-200 border-2 border-transparent hover:bg-gray-600'
              }
              ${submitted ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
            `}
          >
            {choice}
          </button>
        ))}
      </div>

      {/* Submit button */}
      <div className="text-center">
        <button
          onClick={handleSubmit}
          disabled={selectedAnswer === null || submitted}
          className={`
            px-8 py-3 rounded-lg font-bold transition-all duration-200
            ${selectedAnswer !== null && !submitted
              ? 'bg-green-600 hover:bg-green-700 text-white cursor-pointer'
              : 'bg-gray-600 text-gray-400 cursor-not-allowed'
            }
          `}
        >
          {submitted ? 'Submitted!' : 'Submit Answer'}
        </button>
      </div>

      {/* Helper text */}
      {!selectedAnswer && !submitted && (
        <p className="text-center text-gray-400 text-sm mt-3">
          Select an answer above, then click Submit
        </p>
      )}
    </div>
  )
}