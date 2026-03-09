import express from 'express'
import { analyzeText, getAnalysisHistory } from '../controllers/analysisController.js'
import { protect } from '../middleware/auth.js'

const router = express.Router()

// All analysis routes require authentication
router.post('/', protect, analyzeText)
router.get('/history', protect, getAnalysisHistory)

export default router
