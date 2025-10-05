# Streamlit Cloud Entry Point
# This file allows Streamlit Cloud to find the app at the root level

import sys
import os

# Add the app directory to the path
app_dir = os.path.join(os.path.dirname(__file__), 'app')
sys.path.insert(0, app_dir)

# Execute the main app file
exec(open(os.path.join(app_dir, 'streamlit_app.py')).read())
