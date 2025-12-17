# ScriptSmith - AI Movie Script Generator with ML Training

## Overview
ScriptSmith is a fully functional AI-powered movie script generator chatbot built with Flask and Gemini 2.5 Flash API. It provides professional scriptwriting assistance with real-time generation, context-aware dialogue, genre-specific formatting, and now includes comprehensive ML training and analytics capabilities.

## Current State
✅ **Fully Operational** - All core and ML features implemented and tested

## Recent Changes (October 27, 2025)
- **Added ML Training Module** - Complete machine learning pipeline with 3 models
- **Integrated Movies Dataset** - 4500 movies with ratings, genres, budgets, and analytics
- **Created ML Dashboard** - Interactive visualization with Plotly charts
- **Enhanced UI** - Improved styling with ML Dashboard navigation
- **Added Analytics** - Dataset statistics, genre distribution, and insights

## Previous Updates (October 5, 2025)
- Initial project creation with complete feature set
- Integrated Gemini 2.5 Flash API for script generation
- Implemented local JSON-based storage for conversations
- Created responsive dark-themed chat UI
- Added genre-specific and feature-type routing
- Built script export functionality with proper formatting

## Core Features
1. **Real-time Script Generation** - Uses Gemini 2.5 Flash API
2. **8 Genre Support** - Thriller, Comedy, Drama, Action, Horror, Sci-Fi, Romance, Fantasy
3. **4 Feature Types** - Dialogue Creation, Scene Structure, Character Development, Story Structure
4. **Context-Aware Conversations** - Maintains conversation history per session
5. **Professional Formatting** - Proper screenplay structure (INT/EXT, character names, action lines)
6. **Local Storage** - JSON-based persistence for chat history and scripts
7. **Script Export** - Download generated scripts with formatting
8. **Modern UI** - Dark theme, typing indicators, responsive design

## ML & Analytics Features
1. **Dataset Processing** - 4500 movies with comprehensive metadata
2. **ML Training Pipeline** - Three models (Linear Regression, Random Forest, Gradient Boosting)
3. **Interactive Visualizations** - Plotly charts for genre distribution, year trends
4. **Model Performance Metrics** - R², RMSE, MAE for model comparison
5. **Feature Importance** - Visual ranking of predictive features
6. **Dataset Statistics** - Real-time analytics on movies, ratings, budgets
7. **Training Dashboard** - Live progress tracking with animated metrics
8. **Data Insights** - Automatic generation of dataset insights

## Tech Stack
- **Backend**: Python Flask, Gemini API (google-genai SDK)
- **ML Libraries**: scikit-learn, pandas, numpy
- **Visualization**: Plotly, matplotlib
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Storage**: Local file-based JSON and CSV
- **API**: Gemini 2.5 Flash model

## Project Structure
```
├── app.py                    # Flask application with API routes
├── script_generator.py       # Gemini integration and script generation logic
├── storage.py               # Local JSON storage management
├── ml_training/
│   ├── __init__.py          # ML module initialization
│   ├── dataset_generator.py # Movies dataset generator
│   └── model_trainer.py     # ML training pipeline
├── templates/
│   ├── index.html           # Main chat interface
│   └── ml_dashboard.html    # ML training dashboard
├── static/
│   ├── css/
│   │   ├── style.css        # Main app dark theme styling
│   │   └── ml_dashboard.css # ML dashboard specific styles
│   └── js/
│       ├── app.js           # Chat interface JavaScript
│       └── ml_dashboard.js  # ML dashboard JavaScript
└── data/
    ├── conversations.json   # Chat history storage
    ├── datasets/
    │   └── movies_dataset.csv # 4500 movies dataset
    ├── ml_results/
    │   └── training_results.json # ML model results
    └── scripts/            # Exported scripts directory
```

## Environment Variables
- `GEMINI_API_KEY` - Required for Gemini API access
- `SESSION_SECRET` - Flask session secret (auto-generated if not set)

## How It Works

### Script Generation Workflow
1. User selects genre and feature type
2. Sends message describing what they want
3. ScriptSmith processes request with context-aware prompts
4. Gemini generates professional script content
5. Response formatted with proper screenplay conventions
6. Conversation saved to local JSON storage
7. User can export complete script at any time

### ML Training Workflow
1. Navigate to ML Dashboard via header button
2. View dataset statistics and visualizations
3. Click "Start Training" to train three ML models
4. Watch real-time progress with animated indicators
5. View model performance comparison (R², RMSE, MAE)
6. Analyze feature importance rankings
7. Explore genre distribution and year trends

## ML Models
- **Linear Regression** - Baseline model for rating prediction
- **Random Forest** - Ensemble model with feature importance
- **Gradient Boosting** - Advanced gradient-based ensemble

## Dataset Details
- **Total Movies**: 4,500
- **Genres**: 16 (Action, Comedy, Drama, Horror, Sci-Fi, Thriller, etc.)
- **Year Range**: 1990-2024
- **Features**: Genre, Director, Budget, Revenue, Votes, Runtime, Rating Category
- **Target**: Movie ratings (1-10 scale)
