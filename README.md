<img width="1664" height="1233" alt="image" src="https://github.com/user-attachments/assets/aa556655-6ee8-499c-b450-a95e5edb9540" />


# Ultimate Health & Nutrition Tracker

## Overview

Ultimate Health & Nutrition Tracker is a full-featured health, nutrition, and lifestyle tracking application built with **Python** and **Streamlit**.  
The project is designed as a real-world **MVP (Minimum Viable Product)** that focuses on practical usability while maintaining a scalable architecture for future AI-driven and data-centric extensions.

This application enables users to track daily nutrition, physical activities, sleep, hydration, and overall health metrics in a single integrated system.

---

## Key Objectives

- Provide an easy-to-use health tracking application for real users
- Demonstrate full-stack Python development using Streamlit and SQLite
- Design a scalable MVP suitable for future AI, analytics, and cloud integration
- Serve as a professional portfolio project for software engineering and health-tech roles

---

## Core Features

### Nutrition & Food Tracking
- Food intake logging with serving-based calculation
- Automatic calculation of:
  - Calories
  - Protein
  - Fat
  - Carbohydrates
  - Fiber
  - Vitamin C
  - Calcium
  - Iron
- Food classification by processing level:
  - Unprocessed
  - Processed
  - Ultra-processed
- Custom food input and extensible food database (CSV-based)

### Weight Tracking
- Daily body weight logging
- Historical weight visualization
- Trend analysis using interactive charts

### Water Intake Tracking
- Daily water intake logging
- Automatic daily aggregation
- Progress comparison against user-defined hydration goals

### Sleep Tracking
- Sleep duration logging
- Sleep history visualization
- Daily and trend-based analysis

### Exercise Tracking
- Exercise type selection
- Duration-based calorie burn estimation (MET-based)
- Exercise history and energy expenditure visualization

### Meal Planning
- Daily meal planning by meal type
- Custom serving sizes and notes
- Editable meal plans

### Gamification System
- Experience Points (XP) for user activities
- Level progression system
- Daily activity streak tracking
- Real-time progress indicators

### Dashboard & Analytics
- Daily nutrition summary
- Macro-nutrient breakdown
- Interactive charts using Plotly
- Food processing distribution analysis
- Rule-based smart health tips

### Data Export
- CSV export (UTF-8 with BOM support)
- Excel export with multiple sheets
- PDF summary report with full Unicode and Thai language support

---

## Technology Stack

### Backend & Logic
- Python 3.10+
- SQLite (local persistent storage)
- Pandas (data manipulation and aggregation)

### Frontend & Visualization
- Streamlit (application framework)
- Plotly (interactive data visualization)

### Reporting & Export
- FPDF (Unicode-enabled PDF generation)
- XlsxWriter (Excel export)

---

### Architectural Notes
- Single-file Streamlit application for rapid MVP iteration
- Clear logical separation using section-based structure
- SQLite used for simplicity and portability
- Designed for future modular refactoring

---

## Database Schema Overview

### food_entries
Stores detailed food consumption records including nutritional totals and timestamps.

### weight_entries
Stores body weight history per user.

### water_entries
Stores hydration logs with timestamps.

### sleep_entries
Stores sleep duration records.

### exercise_entries
Stores exercise type, duration, and estimated calories burned.

### meal_plan
Stores planned meals by date and meal type.

### gamification
Stores XP, level, streak, and last activity timestamp.

---

## Installation & Local Setup

### Prerequisites
- Python 3.10 or later
- pip

### Setup Instructions

```bash
# Clone the repository
git clone https://github.com/jakkapat-kingthong/ultimate-health-nutrition-tracker.git
cd ultimate-health-nutrition-tracker

# Create virtual environment
python -m venv .venv

# Activate environment (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
Design Philosophy

Focus on real usability rather than demo-only features

Prioritize clarity and maintainability over premature optimization

Avoid unnecessary frameworks or services

Build with a clear path from MVP to production-grade system

Known Limitations

Single-file architecture (intentional for MVP stage)

Local SQLite database (not cloud-based)

Basic authentication using session state

Rule-based recommendations (no AI model yet)

Roadmap
Phase 1: Refactoring

Modularize codebase (db, services, ui layers)

Improve state management

Reduce global dependencies

Phase 2: Advanced Features

User profile (BMI, BMR, TDEE)

Weekly and monthly reports

Nutrition scoring system

Phase 3: AI & Cloud

AI-based meal recommendation

AI health coach (chat interface)

Cloud database and authentication

Mobile-responsive deployment

Author

Jakkapat Kingthong
Computer Engineering
AI & Robotics Enthusiast

This project is developed as part of a professional portfolio focusing on health-tech, data-driven applications, and applied software engineering.
## Project Architecture

