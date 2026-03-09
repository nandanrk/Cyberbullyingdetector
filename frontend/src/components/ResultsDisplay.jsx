import { useEffect, useRef } from 'react'
import './ResultsDisplay.css'

const OFFENSE_META = {
    none: { icon: '✅', label: 'None', color: '#10b981' },
    aggression: { icon: '😤', label: 'Aggression', color: '#f59e0b' },
    attack: { icon: '🗡️', label: 'Personal Attack', color: '#f97316' },
    harassment: { icon: '⚠️', label: 'Harassment', color: '#ef4444' },
    hate_speech: { icon: '🚫', label: 'Hate Speech', color: '#dc2626' },
    toxicity: { icon: '☣️', label: 'Toxicity', color: '#7c3aed' },
    discrimination: { icon: '🔴', label: 'Discrimination', color: '#b91c1c' },
}

const SEVERITY_META = {
    none: { label: 'None', color: '#10b981', bg: 'rgba(16,185,129,0.12)', pct: 0 },
    low: { label: 'Low', color: '#f59e0b', bg: 'rgba(245,158,11,0.12)', pct: 33 },
    medium: { label: 'Medium', color: '#f97316', bg: 'rgba(249,115,22,0.12)', pct: 66 },
    high: { label: 'High', color: '#ef4444', bg: 'rgba(239,68,68,0.12)', pct: 100 },
}

function ConfidenceBar({ value }) {
    const pct = Math.round((value ?? 0) * 100)
    const color = pct >= 80 ? '#ef4444' : pct >= 50 ? '#f97316' : '#10b981'
    const barRef = useRef(null)

    useEffect(() => {
        if (barRef.current) {
            barRef.current.style.width = '0%'
            requestAnimationFrame(() => {
                requestAnimationFrame(() => {
                    if (barRef.current) barRef.current.style.width = `${pct}%`
                })
            })
        }
    }, [pct])

    return (
        <div className="conf-wrap">
            <div className="conf-labels">
                <span>Confidence</span>
                <span className="conf-value" style={{ color }}>{pct}%</span>
            </div>
            <div className="conf-track">
                <div
                    ref={barRef}
                    className="conf-bar"
                    style={{ background: `linear-gradient(90deg, ${color}aa, ${color})` }}
                />
            </div>
        </div>
    )
}

function ModelBadge({ name, pred }) {
    const safe = !pred.is_bullying
    return (
        <div className={`model-badge ${safe ? 'model-safe' : 'model-danger'}`}>
            <span className="model-badge-name">{name.replace('_', ' ')}</span>
            <span className="model-badge-result">{safe ? '✓ Safe' : '✗ Flagged'}</span>
            <span className="model-badge-conf">{Math.round((pred.confidence ?? 0) * 100)}%</span>
        </div>
    )
}

function ResultsDisplay({ results }) {
    const {
        is_bullying,
        confidence,
        offense_type = 'none',
        severity = 'none',
        original_text,
        recommendations = [],
        individual_predictions,
    } = results

    const offense = OFFENSE_META[offense_type] ?? OFFENSE_META.none
    const sev = SEVERITY_META[severity] ?? SEVERITY_META.none

    const traditionalModels = individual_predictions?.traditional_models ?? {}
    const dlModels = individual_predictions?.deep_learning_models ?? {}
    const allModels = { ...traditionalModels, ...dlModels }

    const topRecs = recommendations.slice(0, 5)

    return (
        <div className="rd-root">
            {/* ── VERDICT BANNER ── */}
            <div className={`rd-verdict ${is_bullying ? 'verdict-danger' : 'verdict-safe'}`}>
                <div className="verdict-glow" />
                <div className="verdict-icon-wrap">
                    {is_bullying ? (
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" className="verdict-svg">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2"
                                d="M12 9v2m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z" />
                        </svg>
                    ) : (
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" className="verdict-svg">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2"
                                d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                        </svg>
                    )}
                </div>
                <div className="verdict-text">
                    <h2>{is_bullying ? 'Cyberbullying Detected' : 'Content is Safe'}</h2>
                    <p>{is_bullying
                        ? 'This content has been flagged by our AI ensemble as potentially harmful.'
                        : 'No harmful content was detected. This text appears safe.'}
                    </p>
                </div>
            </div>

            {/* ── METRICS ROW ── */}
            <div className="rd-metrics">
                {/* Confidence */}
                <div className="metric-card">
                    <p className="metric-label">AI Confidence</p>
                    <ConfidenceBar value={confidence} />
                </div>

                {/* Offense type */}
                <div className="metric-card">
                    <p className="metric-label">Offense Type</p>
                    <div className="offense-pill" style={{ borderColor: offense.color, color: offense.color }}>
                        <span className="offense-icon">{offense.icon}</span>
                        <span>{offense.label}</span>
                    </div>
                </div>

                {/* Severity */}
                <div className="metric-card">
                    <p className="metric-label">Severity Level</p>
                    <div className="sev-wrap">
                        <div className="sev-badge" style={{ background: sev.bg, color: sev.color, borderColor: sev.color }}>
                            {sev.label}
                        </div>
                        <div className="sev-bar-track">
                            <div
                                className="sev-bar-fill"
                                style={{ width: `${sev.pct}%`, background: sev.color }}
                            />
                        </div>
                    </div>
                </div>
            </div>

            {/* ── MODEL CONSENSUS ── */}
            {Object.keys(allModels).length > 0 && (
                <div className="rd-section">
                    <h3 className="section-title">
                        <span className="section-icon">🤖</span> Model Consensus
                    </h3>
                    <div className="model-grid">
                        {Object.entries(allModels).map(([name, pred]) => (
                            <ModelBadge key={name} name={name} pred={pred} />
                        ))}
                    </div>
                </div>
            )}

            {/* ── ANALYZED TEXT ── */}
            <div className="rd-section">
                <h3 className="section-title">
                    <span className="section-icon">📝</span> Analyzed Text
                </h3>
                <blockquote className="analyzed-quote">
                    &ldquo;{original_text}&rdquo;
                </blockquote>
            </div>

            {/* ── RECOMMENDATIONS ── */}
            {topRecs.length > 0 && (
                <div className="rd-section">
                    <h3 className="section-title">
                        <span className="section-icon">💡</span> Recommended Actions
                    </h3>
                    <ul className="rec-list">
                        {topRecs.map((rec, i) => (
                            <li key={i} className="rec-item">
                                <span className="rec-num">{i + 1}</span>
                                <span>{rec}</span>
                            </li>
                        ))}
                    </ul>
                </div>
            )}

            {/* ── FOOTER ── */}
            <div className="rd-footer">
                <svg width="14" height="14" viewBox="0 0 20 20" fill="currentColor">
                    <path fillRule="evenodd" d="M6.267 3.455a3.066 3.066 0 001.745-.723 3.066 3.066 0 013.976 0 3.066 3.066 0 001.745.723 3.066 3.066 0 012.812 2.812c.051.643.304 1.254.723 1.745a3.066 3.066 0 010 3.976 3.066 3.066 0 00-.723 1.745 3.066 3.066 0 01-2.812 2.812 3.066 3.066 0 00-1.745.723 3.066 3.066 0 01-3.976 0 3.066 3.066 0 00-1.745-.723 3.066 3.066 0 01-2.812-2.812 3.066 3.066 0 00-.723-1.745 3.066 3.066 0 010-3.976 3.066 3.066 0 00.723-1.745 3.066 3.066 0 012.812-2.812zm7.44 5.252a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                </svg>
                Ensemble of 5 ML models · Naive Bayes · SVM (Linear + RBF) · CNN · DNN
            </div>
        </div>
    )
}

export default ResultsDisplay
