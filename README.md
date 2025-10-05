# AVOXI Billing Analysis Dashboard

A Streamlit dashboard for analyzing AVOXI billing data with scenario planning capabilities.

## Features

- **Interactive Scenario Analysis**: Adjust Mobile and Landline rate increases using sidebar sliders
- **Multiple Analysis Views**: 
  - Client Analysis
  - Country Analysis  
  - Vendor Analysis
  - Number Type Analysis
  - Raw Data View
- **Real-time Updates**: Dashboard updates automatically when sliders are changed
- **Data Export**: Download filtered data as CSV
- **Professional Visualizations**: Bar charts and formatted tables

## 🚀 Quick Start

### Option 1: Local Development
```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/avoxi-billing-dashboard.git
cd avoxi-billing-dashboard

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate     # On Windows

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the dashboard
streamlit run app/streamlit_app.py
```

### Option 2: Easy Run Script
```bash
./run_dashboard.sh
```

### Option 3: Live Demo
🌐 **[View Live Dashboard](https://YOUR_APP_URL.streamlit.app)** (Update with your Streamlit Cloud URL)

The dashboard will open in your browser at `http://localhost:8501`

## Data Requirements

Ensure the following file is in the root directory:
- `Billing_File_022025.xlsx` - Excel file containing:
  - Monthly billing sheets: "Jan", "Feb", "March"
  - Rate sheets: "Rates - Clients", "Rates - Carrier"

## Dashboard Usage

### Sidebar Controls
- **Mobile Rate Increase %**: Slider to adjust mobile rate increases (default: 7%)
- **Landline Rate Increase %**: Slider to adjust landline rate increases (default: 20%)

### Main Dashboard Tabs

1. **Client Analysis**: View gross margins grouped by customer
2. **Country Analysis**: View gross margins grouped by country
3. **Vendor Analysis**: View gross margins grouped by vendor
4. **Number Type Analysis**: View gross margins grouped by number type (Mobile/Landline)
5. **Raw Data**: View and filter the complete dataset

Each analysis tab shows:
- Current rates summary table and chart
- Scenario analysis with adjusted rates
- Interactive bar charts showing gross margin percentages

### Raw Data Tab Features
- Overview metrics (Total Calls, Revenue, Cost, Margin %)
- Multi-select filters for Customers, Countries, and Vendors
- CSV export functionality
- Toggle to show/hide scenario columns

## Technical Details

The dashboard replicates the analysis logic from the Jupyter notebook:
- Applies client billing rules (per-minute billing)
- Implements vendor-specific billing increments
- Calculates gross margins and percentages
- Performs scenario analysis with rate adjustments

## Dependencies

- pandas>=1.5.0
- numpy>=1.21.0
- streamlit>=1.28.0
- openpyxl>=3.1.0
- plotly>=5.15.0
- pathlib2>=2.3.7
