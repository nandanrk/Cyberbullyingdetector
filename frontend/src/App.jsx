import { useState, useEffect } from 'react'
import Login from './components/Login'
import Signup from './components/Signup'
import Dashboard from './components/Dashboard'
import './App.css'

function App() {
    const [user, setUser] = useState(null)
    const [showSignup, setShowSignup] = useState(false)
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        // Check if user is already logged in
        const token = localStorage.getItem('token')
        const userData = localStorage.getItem('user')

        if (token && userData) {
            setUser(JSON.parse(userData))
        }
        setLoading(false)
    }, [])

    const handleLogin = (userData) => {
        setUser(userData)
        localStorage.setItem('token', userData.token)
        localStorage.setItem('user', JSON.stringify(userData))
    }

    const handleLogout = () => {
        setUser(null)
        localStorage.removeItem('token')
        localStorage.removeItem('user')
    }

    const toggleAuthMode = () => {
        setShowSignup(!showSignup)
    }

    if (loading) {
        return (
            <div className="app loading-screen">
                <div className="spinner-large"></div>
            </div>
        )
    }

    return (
        <div className="app">
            {!user ? (
                showSignup ? (
                    <Signup onSignup={handleLogin} onToggle={toggleAuthMode} />
                ) : (
                    <Login onLogin={handleLogin} onToggle={toggleAuthMode} />
                )
            ) : (
                <Dashboard user={user} onLogout={handleLogout} />
            )}
        </div>
    )
}

export default App
