import express from 'express'
import cors from 'cors'
import dotenv from 'dotenv'
import connectDB from './config/database.js'
import authRoutes from './routes/authRoutes.js'
import analysisRoutes from './routes/analysisRoutes.js'

// Load environment variables
dotenv.config()

// Connect to MongoDB
connectDB()

// Initialize Express app
const app = express()

// Middleware
app.use(cors({
    origin: process.env.FRONTEND_URL || 'http://localhost:3000',
    credentials: true
}))
app.use(express.json())
app.use(express.urlencoded({ extended: true }))

// Request logging middleware
app.use((req, res, next) => {
    console.log(`${req.method} ${req.path}`)
    next()
})

// Routes
app.use('/api/auth', authRoutes)
app.use('/api/analyze', analysisRoutes)

// Health check endpoint
app.get('/api/health', (req, res) => {
    res.json({
        status: 'healthy',
        timestamp: new Date().toISOString(),
        mongodb: 'connected',
        environment: process.env.NODE_ENV
    })
})

// Root endpoint
app.get('/', (req, res) => {
    res.json({
        message: 'Cyberbullying Detector API',
        version: '1.0.0',
        endpoints: {
            auth: '/api/auth',
            analyze: '/api/analyze',
            health: '/api/health'
        }
    })
})

// Error handling middleware
app.use((err, req, res, next) => {
    console.error('Error:', err)
    res.status(err.status || 500).json({
        message: err.message || 'Internal server error',
        ...(process.env.NODE_ENV === 'development' && { stack: err.stack })
    })
})

// 404 handler
app.use((req, res) => {
    res.status(404).json({ message: 'Route not found' })
})

// Start server
const PORT = process.env.PORT || 4000
app.listen(PORT, () => {
    console.log('\n' + '='.repeat(50))
    console.log('🚀 Cyberbullying Detector Backend Server')
    console.log('='.repeat(50))
    console.log(`✓ Server running on port ${PORT}`)
    console.log(`✓ Environment: ${process.env.NODE_ENV}`)
    console.log(`✓ API URL: http://localhost:${PORT}`)
    console.log(`✓ Frontend URL: ${process.env.FRONTEND_URL}`)
    console.log('='.repeat(50) + '\n')
})

export default app
