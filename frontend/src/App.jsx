import React from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import Login from './pages/Login.jsx'
import Signup from './pages/Signup.jsx'
import Home from './pages/Home.jsx'
import Game from './pages/Game.jsx'

/*
  App.jsx - Main app component with React Router setup
  - Sets up routing for Login, Signup, Home, and Game pages
  - Protects routes that require authentication
  - Redirects based on user login status
*/
export default function App() {
  // Helper function to check if user is logged in
  const isAuthenticated = () => {
    try {
      return Boolean(localStorage.getItem('solveit_user'))
    } catch {
      return false
    }
  }

  // Component to protect authenticated routes
  const ProtectedRoute = ({ children }) => {
    return isAuthenticated() ? children : <Navigate to="/login" replace />
  }

  return (
    <Router>
      <div className="min-h-screen bg-gray-900 text-white">
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/signup" element={<Signup />} />
          <Route 
            path="/home" 
            element={
              <ProtectedRoute>
                <Home />
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/game" 
            element={
              <ProtectedRoute>
                <Game />
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/" 
            element={<Navigate to={isAuthenticated() ? "/home" : "/login"} replace />} 
          />
        </Routes>
      </div>
    </Router>
  )
}