import axios from 'axios'
import User from '../models/User.js'

// @desc    Analyze text for cyberbullying
// @route   POST /api/analyze
// @access  Private
export const analyzeText = async (req, res) => {
    try {
        const { text } = req.body

        if (!text || text.trim().length === 0) {
            return res.status(400).json({ message: 'Please provide text to analyze' })
        }

        // Call ML API
        let prediction
        try {
            const mlResponse = await axios.post(`${process.env.ML_API_URL}/predict`, {
                text: text
            }, {
                timeout: 30000
            })

            const data = mlResponse.data

            // Support both flat and nested response formats
            if (data.is_bullying !== undefined) {
                prediction = {
                    is_bullying: data.is_bullying,
                    confidence: data.confidence,
                    offense_type: data.offense_type,
                    severity: data.severity
                }
            } else {
                prediction = data.ensemble_prediction
            }
        } catch (mlError) {
            console.log('ML API not available, using mock data:', mlError.message)

            const lower = text.toLowerCase()
            const isBullying = ['hate', 'stupid', 'kill', 'idiot', 'ugly', 'loser', 'dumb'].some(w => lower.includes(w))

            prediction = {
                is_bullying: isBullying,
                confidence: isBullying ? 0.85 : 0.12,
                offense_type: isBullying ? 'harassment' : 'none',
                severity: isBullying ? 'medium' : 'none'
            }
        }

        // Generate recommendations
        const recommendations = generateRecommendations(prediction)

        // Save to user's analysis history
        if (req.user) {
            const user = await User.findById(req.user._id)
            user.analysisHistory.push({
                text: text,
                result: prediction,
                timestamp: new Date()
            })

            if (user.analysisHistory.length > 100) {
                user.analysisHistory = user.analysisHistory.slice(-100)
            }

            await user.save()
        }

        res.json({
            original_text: text,
            is_bullying: prediction.is_bullying,
            confidence: prediction.confidence,
            offense_type: prediction.offense_type,
            severity: prediction.severity,
            ensemble_prediction: prediction,
            recommendations
        })

    } catch (error) {
        console.error('Analyze error:', error)
        res.status(500).json({ message: 'Error analyzing text' })
    }
}


// @desc    Get user's analysis history
// @route   GET /api/analyze/history
// @access  Private
export const getAnalysisHistory = async (req, res) => {
    try {
        const user = await User.findById(req.user._id)

        // Return last 50 analyses
        const history = user.analysisHistory.slice(-50).reverse()

        res.json(history)
    } catch (error) {
        console.error('Get history error:', error)
        res.status(500).json({ message: 'Error fetching analysis history' })
    }
}

// Helper function to generate recommendations
function generateRecommendations(prediction) {
    if (!prediction.is_bullying) {
        return ['No action required', 'Content appears safe']
    }

    const severity = prediction.severity?.toLowerCase()

    if (severity === 'high') {
        return [
            'Immediately block user',
            'Report to moderators',
            'Remove content',
            'Consider account suspension',
            'Document incident for legal purposes'
        ]
    } else if (severity === 'medium') {
        return [
            'Flag content for moderator review',
            'Send warning to user',
            'Monitor user activity closely',
            'Add to watchlist',
            'Consider temporary restrictions'
        ]
    } else {
        return [
            'Monitor content',
            'Log incident for tracking',
            'Consider educational intervention',
            'Review user history'
        ]
    }
}
