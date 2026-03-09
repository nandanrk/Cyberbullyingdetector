import { useState, useEffect } from 'react'
import InputForm from './InputForm'
import ResultsDisplay from './ResultsDisplay'
import './Dashboard.css'

function Dashboard({ user, onLogout }) {
    const [results, setResults] = useState(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState(null)
    const [history, setHistory] = useState([])
    const [showHistory, setShowHistory] = useState(false)

    // Load analysis history on mount
    useEffect(() => {
        fetchHistory()
    }, [])

    const fetchHistory = async () => {
        try {
            const token = localStorage.getItem('token')
            const res = await fetch('http://localhost:4000/api/analyze/history', {
                headers: { 'Authorization': `Bearer ${token}` }
            })
            if (res.ok) {
                const data = await res.json()
                setHistory(data)
            }
        } catch (_) { /* silent */ }
    }

    const handleAnalyze = async (text) => {
        setLoading(true)
        setError(null)
        setResults(null)

        try {
            const token = localStorage.getItem('token')
            const response = await fetch('http://localhost:4000/api/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({ text }),
            })

            if (!response.ok) throw new Error('Analysis failed. Please try again.')

            const data = await response.json()
            setResults(data)
            fetchHistory() // refresh history after new analysis
        } catch (err) {
            setError(err.message)
        } finally {
            setLoading(false)
        }
    }

    const handleReset = () => {
        setResults(null)
        setError(null)
    }

    const totalAnalyses = history.length
    const bullying = history.filter(h => h.result?.is_bullying).length
    const safe = totalAnalyses - bullying

    return (
        <div className="dashboard">
            <div className="dashboard-container">
                {/* ── HEADER ── */}
                <header className="dashboard-header">
                    <div className="header-content">
                        <div className="logo-area">
                            <div className="logo-shield">
                                <svg width="28" height="28" viewBox="0 0 40 40" fill="none">
                                    <path d="M20 5L5 12V20C5 28.284 11.716 35 20 35C28.284 35 35 28.284 35 20V12L20 5Z"
                                        fill="url(#shieldGrad)" />
                                    <path d="M14 20l4 4 8-8" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
                                    <defs>
                                        <linearGradient id="shieldGrad" x1="5" y1="5" x2="35" y2="35">
                                            <stop offset="0%" stopColor="#667eea" />
                                            <stop offset="100%" stopColor="#764ba2" />
                                        </linearGradient>
                                    </defs>
                                </svg>
                            </div>
                            <div className="header-text">
                                <h1>CyberGuard AI</h1>
                                <p>AI-powered cyberbullying detection</p>
                            </div>
                        </div>

                        <div className="header-actions">
                            <button
                                className={`btn-history ${showHistory ? 'active' : ''}`}
                                onClick={() => setShowHistory(v => !v)}
                                title="Analysis History"
                            >
                                <svg width="16" height="16" viewBox="0 0 20 20" fill="currentColor">
                                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
                                </svg>
                                History
                                {totalAnalyses > 0 && <span className="history-count">{totalAnalyses}</span>}
                            </button>

                            <div className="user-chip">
                                <div className="user-avatar">{user.name.charAt(0).toUpperCase()}</div>
                                <span className="user-name">{user.name}</span>
                            </div>

                            <button onClick={onLogout} className="btn-logout" title="Logout">
                                <svg width="16" height="16" viewBox="0 0 20 20" fill="currentColor">
                                    <path fillRule="evenodd" d="M3 3a1 1 0 00-1 1v12a1 1 0 102 0V4a1 1 0 00-1-1zm10.293 9.293a1 1 0 001.414 1.414l3-3a1 1 0 000-1.414l-3-3a1 1 0 10-1.414 1.414L14.586 9H7a1 1 0 100 2h7.586l-1.293 1.293z" clipRule="evenodd" />
                                </svg>
                                <span>Logout</span>
                            </button>
                        </div>
                    </div>

                    {/* Stats bar */}
                    {totalAnalyses > 0 && (
                        <div className="stats-bar">
                            <div className="stat-item">
                                <span className="stat-val">{totalAnalyses}</span>
                                <span className="stat-lbl">Total Analyses</span>
                            </div>
                            <div className="stat-divider" />
                            <div className="stat-item">
                                <span className="stat-val danger">{bullying}</span>
                                <span className="stat-lbl">Flagged</span>
                            </div>
                            <div className="stat-divider" />
                            <div className="stat-item">
                                <span className="stat-val success">{safe}</span>
                                <span className="stat-lbl">Safe</span>
                            </div>
                            <div className="stat-divider" />
                            <div className="stat-item">
                                <span className="stat-val">{totalAnalyses ? Math.round((bullying / totalAnalyses) * 100) : 0}%</span>
                                <span className="stat-lbl">Bullying Rate</span>
                            </div>
                        </div>
                    )}
                </header>

                <div className="dashboard-body">
                    {/* ── HISTORY PANEL ── */}
                    {showHistory && (
                        <aside className="history-panel">
                            <h3 className="history-title">
                                <svg width="16" height="16" viewBox="0 0 20 20" fill="currentColor">
                                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
                                </svg>
                                Recent Analyses
                            </h3>
                            {history.length === 0 ? (
                                <p className="history-empty">No analyses yet.</p>
                            ) : (
                                <ul className="history-list">
                                    {history.slice(0, 20).map((item, i) => (
                                        <li key={i} className={`history-item ${item.result?.is_bullying ? 'hi-danger' : 'hi-safe'}`}>
                                            <span className="hi-dot">{item.result?.is_bullying ? '🔴' : '🟢'}</span>
                                            <div className="hi-content">
                                                <p className="hi-text">{item.text?.slice(0, 60)}{item.text?.length > 60 ? '…' : ''}</p>
                                                <p className="hi-meta">
                                                    {item.result?.offense_type?.replace('_', ' ')} · {item.result?.severity}
                                                </p>
                                            </div>
                                        </li>
                                    ))}
                                </ul>
                            )}
                        </aside>
                    )}

                    {/* ── MAIN CONTENT ── */}
                    <main className="dashboard-main">
                        <InputForm
                            onAnalyze={handleAnalyze}
                            loading={loading}
                            onReset={handleReset}
                            hasResults={!!results}
                        />

                        {error && !results && (
                            <div className="error-banner">
                                <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
                                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                                </svg>
                                {error}
                            </div>
                        )}

                        {results && <ResultsDisplay results={results} />}
                    </main>
                </div>

                <footer className="dashboard-footer">
                    <p>Powered by ensemble ML · Naive Bayes · SVM · CNN · DNN</p>
                    <p className="footer-note">For educational &amp; moderation purposes only</p>
                </footer>
            </div>
        </div>
    )
}

export default Dashboard
