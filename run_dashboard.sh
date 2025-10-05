#!/bin/bash

# AVOXI Billing Analysis Dashboard Runner
# This script activates the virtual environment and runs the Streamlit dashboard

echo "🚀 Starting AVOXI Billing Analysis Dashboard..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run: python -m venv venv"
    exit 1
fi

# Check if data file exists
if [ ! -f "Billing_File_022025.xlsx" ]; then
    echo "❌ Data file 'Billing_File_022025.xlsx' not found in root directory"
    exit 1
fi

# Activate virtual environment and run Streamlit
echo "📊 Activating virtual environment and starting dashboard..."
source venv/bin/activate && streamlit run app/streamlit_app.py

echo "✅ Dashboard stopped"
