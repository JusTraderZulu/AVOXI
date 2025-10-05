# AVOXI Dashboard - Deployment Guide

## 🚀 Streamlit Cloud Deployment

### Prerequisites
- GitHub account
- Streamlit Cloud account (free at [share.streamlit.io](https://share.streamlit.io))
- Data file: `Billing_File_022025.xlsx`

### Step 1: GitHub Repository Setup

1. **Create new repository** on GitHub:
   - Repository name: `avoxi-billing-dashboard`
   - Description: `AVOXI Billing Analysis Dashboard with Scenario Planning`
   - Public or Private (your choice)
   - Initialize with README: No (we have our own)

2. **Push code to repository**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: AVOXI Billing Dashboard"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/avoxi-billing-dashboard.git
   git push -u origin main
   ```

### Step 2: Streamlit Cloud Deployment

1. **Go to [share.streamlit.io](https://share.streamlit.io)**
2. **Sign in** with your GitHub account
3. **Click "New app"**
4. **Configure deployment**:
   - Repository: `YOUR_USERNAME/avoxi-billing-dashboard`
   - Branch: `main`
   - Main file path: `app/streamlit_app.py`
   - App URL: `avoxi-billing-dashboard` (or custom name)

5. **Click "Deploy!"**

### Step 3: Data File Upload

**Important**: The Excel file `Billing_File_022025.xlsx` needs to be in the repository root for the app to work.

**Options for data file**:

#### Option A: Include in Repository (if data is not sensitive)
```bash
git add Billing_File_022025.xlsx
git commit -m "Add billing data file"
git push
```

#### Option B: Use Streamlit Secrets (recommended for sensitive data)
1. In Streamlit Cloud, go to your app settings
2. Add secrets for database connection or file URL
3. Modify app to load data from secure source

#### Option C: File Upload Widget (for demo purposes)
Add file uploader to the app for users to upload their own data files.

### Step 4: Verify Deployment

1. **Check app URL**: Your app will be available at `https://YOUR_USERNAME-avoxi-billing-dashboard-app-streamlit-app-xxxxx.streamlit.app/`
2. **Test functionality**:
   - Executive Summary loads correctly
   - Sliders work and update data
   - All tabs display properly
   - Charts render without errors
   - 45% target margin calculator works

### Step 5: Custom Domain (Optional)

For professional deployment:
1. **Streamlit Cloud Pro** allows custom domains
2. **Alternative**: Deploy to other platforms (Heroku, AWS, etc.)

## 🔧 Troubleshooting

### Common Issues:

#### 1. **File Not Found Error**
```
FileNotFoundError: Billing_File_022025.xlsx
```
**Solution**: Ensure data file is in repository root or update file path in code.

#### 2. **Memory Issues**
**Solution**: Streamlit Cloud has memory limits. Consider:
- Data sampling for large files
- Caching optimization
- Data preprocessing

#### 3. **Dependency Issues**
**Solution**: Check `requirements.txt` versions match your local environment.

#### 4. **Plotly Charts Not Displaying**
**Solution**: Ensure plotly version compatibility in requirements.txt.

## 📊 Performance Optimization

### For Production Deployment:

1. **Add caching**:
   ```python
   @st.cache_data(ttl=3600)  # Cache for 1 hour
   def load_data():
       # ... existing code
   ```

2. **Optimize data loading**:
   - Load only necessary columns
   - Sample large datasets
   - Preprocess data offline

3. **Add error handling**:
   ```python
   try:
       data = load_data()
   except Exception as e:
       st.error(f"Error loading data: {e}")
       st.stop()
   ```

## 🔐 Security Considerations

### For Production Use:

1. **Environment Variables**: Use Streamlit secrets for sensitive data
2. **Authentication**: Add user authentication if needed
3. **Data Privacy**: Ensure compliance with data protection regulations
4. **Access Control**: Consider private repository for sensitive business data

## 📱 Mobile Optimization

The dashboard is responsive, but for better mobile experience:
1. Test on mobile devices
2. Consider simplified mobile layout
3. Optimize chart sizes for smaller screens

## 🚀 Go Live Checklist

- [ ] Repository created and code pushed
- [ ] Data file included or alternative data source configured
- [ ] Streamlit Cloud app deployed successfully
- [ ] All functionality tested on live app
- [ ] Custom domain configured (if needed)
- [ ] Team access granted (if collaborative)
- [ ] Documentation updated with live URL
- [ ] Stakeholders notified of deployment

## 📞 Support

For deployment issues:
- **Streamlit Community**: [discuss.streamlit.io](https://discuss.streamlit.io)
- **Streamlit Docs**: [docs.streamlit.io](https://docs.streamlit.io)
- **GitHub Issues**: Create issues in your repository

---

**Your AVOXI Dashboard will be live and accessible to stakeholders worldwide! 🌍**
