import { useState } from 'react'
import './InputForm.css'

const EXAMPLES = [
    { label: '😤 Harassment', text: "You're so stupid, nobody likes you!" },
    { label: '🚫 Hate Speech', text: "I hate people like you, go away forever." },
    { label: '⛔ Threat', text: "I'll make you regret this, you're done." },
    { label: '✅ Positive', text: "Great job on the project! Keep up the good work." },
]

function InputForm({ onAnalyze, loading, onReset, hasResults }) {
    const [text, setText] = useState('')
    const maxChars = 500

    const handleTextChange = (e) => {
        const val = e.target.value
        if (val.length <= maxChars) setText(val)
    }

    const handleSubmit = (e) => {
        e.preventDefault()
        if (text.trim() && !loading) onAnalyze(text)
    }

    const handleClear = () => {
        setText('')
        onReset()
    }

    const setExample = (exText) => {
        setText(exText)
        onReset()
    }

    const charCount = text.length
    const charClass = charCount > maxChars * 0.9 ? (charCount >= maxChars ? 'danger' : 'warning') : ''

    return (
        <div className="input-form-container">
            <div className="form-header">
                <div className="form-header-icon">🔍</div>
                <div className="form-header-text">
                    <h2>Analyze Text Content</h2>
                    <p>Paste any social media comment, message, or post to detect cyberbullying</p>
                </div>
            </div>

            <form onSubmit={handleSubmit} className="input-form">
                <div className="textarea-wrapper">
                    <textarea
                        value={text}
                        onChange={handleTextChange}
                        placeholder="Enter text to analyze… (e.g., a social media comment, chat message, or post)"
                        className="text-input"
                        rows="5"
                        disabled={loading}
                    />
                    <div className="char-counter">
                        <span className={charClass}>{charCount} / {maxChars}</span>
                    </div>
                </div>

                <div className="form-actions">
                    <button
                        type="submit"
                        id="analyze-btn"
                        className="btn btn-primary"
                        disabled={!text.trim() || loading}
                    >
                        {loading ? (
                            <>
                                <span className="spinner" />
                                Analyzing…
                            </>
                        ) : (
                            <>
                                <svg width="17" height="17" viewBox="0 0 20 20" fill="currentColor">
                                    <path fillRule="evenodd" d="M6.267 3.455a3.066 3.066 0 001.745-.723 3.066 3.066 0 013.976 0 3.066 3.066 0 001.745.723 3.066 3.066 0 012.812 2.812c.051.643.304 1.254.723 1.745a3.066 3.066 0 010 3.976 3.066 3.066 0 00-.723 1.745 3.066 3.066 0 01-2.812 2.812 3.066 3.066 0 00-1.745.723 3.066 3.066 0 01-3.976 0 3.066 3.066 0 00-1.745-.723 3.066 3.066 0 01-2.812-2.812 3.066 3.066 0 00-.723-1.745 3.066 3.066 0 010-3.976 3.066 3.066 0 00.723-1.745 3.066 3.066 0 012.812-2.812zm7.44 5.252a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                                </svg>
                                Analyze Content
                            </>
                        )}
                    </button>

                    {(text || hasResults) && (
                        <button
                            type="button"
                            id="clear-btn"
                            onClick={handleClear}
                            className="btn btn-secondary"
                            disabled={loading}
                        >
                            <svg width="16" height="16" viewBox="0 0 20 20" fill="currentColor">
                                <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                            </svg>
                            Clear
                        </button>
                    )}
                </div>

                <div className="quick-examples">
                    <p className="examples-label">Quick examples</p>
                    <div className="example-chips">
                        {EXAMPLES.map(({ label, text: exText }) => (
                            <button
                                key={label}
                                type="button"
                                className="example-chip"
                                onClick={() => setExample(exText)}
                                disabled={loading}
                            >
                                {label}
                            </button>
                        ))}
                    </div>
                </div>
            </form>
        </div>
    )
}

export default InputForm
