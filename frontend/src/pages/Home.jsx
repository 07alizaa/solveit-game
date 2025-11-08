import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'

/*
  Home.jsx - Welcome page after login
  - Displays welcome message with username from localStorage
  - Shows start game button that navigates to Game page
  - Includes logout functionality
  - Shows basic game statistics if available
*/
export default function Home() {
  const [user, setUser] = useState(null)
  const navigate = useNavigate()

  // Load user data from localStorage on component mount
  useEffect(() => {
    const userData = localStorage.getItem('solveit_user')
    if (userData) {
      try {
        setUser(JSON.parse(userData))
      } catch {
        // If parsing fails, redirect to login
        navigate('/login')
      }
    } else {
      navigate('/login')
    }
  }, [navigate])

  // Handle logout
  const handleLogout = () => {
    localStorage.removeItem('solveit_user')
    navigate('/login')
  }

  // Handle start game
  const handleStartGame = () => {
    navigate('/game')
  }

  if (!user) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-white">Loading...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen px-4 py-8">
      <div className="max-w-4xl mx-auto">
        {/* Header with logout */}
        <div className="flex justify-between items-center mb-8">
          <h1 className="text-3xl font-bold text-blue-400">SolveIt Game</h1>
          <button
            onClick={handleLogout}
            className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded"
          >
            Logout
          </button>
        </div>

        {/* Welcome section */}
        <div className="bg-gray-800 rounded-lg p-6 mb-6">
          <h2 className="text-2xl font-bold mb-4 text-white">
            Welcome back, {user.username}! 👋
          </h2>
          <p className="text-gray-300 mb-6">
            Ready to challenge your math skills? Test yourself with our interactive 
            math problems and see how quickly you can solve them!
          </p>
          
          <button
            onClick={handleStartGame}
            className="bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 px-6 rounded-lg text-lg transition-colors"
          >
            🎮 Start New Game
          </button>
        </div>

        {/* Game features */}
        <div className="grid md:grid-cols-3 gap-4">
          <div className="bg-gray-800 rounded-lg p-4">
            <h3 className="text-lg font-semibold text-green-400 mb-2">Multiple Difficulties</h3>
            <p className="text-gray-300 text-sm">
              Choose from Easy, Medium, or Hard difficulty levels to match your skill.
            </p>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4">
            <h3 className="text-lg font-semibold text-yellow-400 mb-2">Math Operations</h3>
            <p className="text-gray-300 text-sm">
              Practice addition, subtraction, multiplication, and division.
            </p>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4">
            <h3 className="text-lg font-semibold text-purple-400 mb-2">Multiple Choice</h3>
            <p className="text-gray-300 text-sm">
              Select the correct answer from multiple options for each question.
            </p>
          </div>
        </div>

        {/* Instructions */}
        <div className="bg-gray-800 rounded-lg p-6 mt-6">
          <h3 className="text-xl font-semibold text-white mb-3">How to Play</h3>
          <ul className="text-gray-300 space-y-2">
            <li>• Choose your preferred difficulty level</li>
            <li>• Answer math questions as quickly and accurately as possible</li>
            <li>• Select the correct answer from the multiple choice options</li>
            <li>• Track your progress and improve your math skills!</li>
          </ul>
        </div>
      </div>
    </div>
  )
}