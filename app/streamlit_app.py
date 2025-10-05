"""
AVOXI Billing Analysis Dashboard

A Streamlit dashboard for analyzing billing data with scenario planning capabilities.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="AVOXI Billing Analysis Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data
def load_data():
    """Load and process the billing data from Excel file."""
    file_path = "Billing_File_022025.xlsx"
    
    # Check if file exists
    if not Path(file_path).exists():
        st.error(f"Data file '{file_path}' not found. Please ensure the file is in the root directory.")
        st.stop()
    
    try:
        # Load Excel sheets
        xls = pd.ExcelFile(file_path)
        
        # Load monthly billing tabs
        jan_df = pd.read_excel(file_path, sheet_name="Jan")
        feb_df = pd.read_excel(file_path, sheet_name="Feb")
        mar_df = pd.read_excel(file_path, sheet_name="March")
        
        # Load rates
        client_rates = pd.read_excel(file_path, sheet_name="Rates - Clients")
        vendor_rates = pd.read_excel(file_path, sheet_name="Rates - Carrier")
        
        # Add month column
        jan_df["Month"] = "Jan"
        feb_df["Month"] = "Feb"
        mar_df["Month"] = "March"
        
        # Combine monthly data
        calls_df = pd.concat([jan_df, feb_df, mar_df], ignore_index=True)
        
        return calls_df, client_rates, vendor_rates
        
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        st.stop()

def vendor_billing(seconds, vendor):
    """Apply vendor-specific billing increments to seconds."""
    if vendor == "Vendor 1":
        # billed in 6s increments
        return np.ceil(seconds / 6) * 6
    elif vendor == "Vendor 2":
        # per second
        return seconds
    elif vendor == "Vendor 3":
        # per minute
        return np.ceil(seconds / 60) * 60
    elif vendor == "Vendor 4":
        # first 30s, then per 6s
        if seconds <= 30:
            return 30
        else:
            return 30 + (np.ceil((seconds - 30) / 6) * 6)
    elif vendor == "Vendor 5":
        # billed in 30s increments
        return np.ceil(seconds / 30) * 30
    else:
        return seconds  # fallback if vendor not matched

@st.cache_data
def process_billing_data(calls_df, client_rates, vendor_rates):
    """Process the raw data to calculate billing metrics."""
    
    # Apply client billing rules (per minute)
    calls_df["Billed_Minutes"] = np.ceil(calls_df["Duration (Seconds)"] / 60)
    
    # Merge with client rates
    calls_df = calls_df.merge(
        client_rates,
        on="Account ID (phone mumber)",
        how="left",
        suffixes=("", "_client")
    )
    
    # Compute Client Revenue
    calls_df["Client_Revenue"] = np.where(
        calls_df["Called From"].str.lower().str.contains("land"),
        calls_df["Billed_Minutes"] * calls_df["LandLine Rate"],
        calls_df["Billed_Minutes"] * calls_df["Mobile Rate"]
    )
    
    # Merge with vendor rates
    calls_df = calls_df.merge(
        vendor_rates,
        on=["Account ID (phone mumber)", "Number Type", "Country"],
        how="left",
        suffixes=("", "_vendor")
    )
    
    # Compute vendor billed seconds
    calls_df["Vendor_Billed_Sec"] = calls_df.apply(
        lambda row: vendor_billing(row["Duration (Seconds)"], row["Vendor"]), axis=1
    )
    
    # Compute Vendor Cost
    calls_df["Vendor_Cost"] = np.where(
        calls_df["Called From"].str.lower().str.contains("land"),
        (calls_df["Vendor_Billed_Sec"] / 60) * calls_df["LandLine Rate_vendor"],
        (calls_df["Vendor_Billed_Sec"] / 60) * calls_df["Mobile Rate_vendor"]
    )
    
    # Compute Gross Margin
    calls_df["Gross_Margin"] = calls_df["Client_Revenue"] - calls_df["Vendor_Cost"]
    calls_df["Gross_Margin_Pct"] = np.where(
        calls_df["Client_Revenue"] > 0,
        (calls_df["Gross_Margin"] / calls_df["Client_Revenue"]) * 100,
        0
    )
    
    return calls_df

def recalc_with_rate_increase(df, mobile_increase=0.07, landline_increase=0.20):
    """Recalculate metrics with adjusted rates for scenario analysis."""
    temp = df.copy()
    
    # Adjusted rates
    temp["Adj_LandLine_Rate"] = temp["LandLine Rate"] * (1 + landline_increase)
    temp["Adj_Mobile_Rate"] = temp["Mobile Rate"] * (1 + mobile_increase)
    
    # Recompute client revenue with adjusted rates
    temp["Adj_Client_Revenue"] = np.where(
        temp["Called From"].str.lower().str.contains("land"),
        temp["Billed_Minutes"] * temp["Adj_LandLine_Rate"],
        temp["Billed_Minutes"] * temp["Adj_Mobile_Rate"]
    )
    
    # Recompute gross margin
    temp["Adj_Gross_Margin"] = temp["Adj_Client_Revenue"] - temp["Vendor_Cost"]
    temp["Adj_Gross_Margin_Pct"] = np.where(
        temp["Adj_Client_Revenue"] > 0,
        (temp["Adj_Gross_Margin"] / temp["Adj_Client_Revenue"]) * 100,
        0
    )
    
    return temp

def create_summary_table(df, group_by, scenario=False):
    """Create summary table grouped by specified column."""
    if scenario:
        revenue_col = "Adj_Client_Revenue"
        margin_col = "Adj_Gross_Margin"
        margin_pct_col = "Adj_Gross_Margin_Pct"
    else:
        revenue_col = "Client_Revenue"
        margin_col = "Gross_Margin"
        margin_pct_col = "Gross_Margin_Pct"
    
    summary = df.groupby(group_by)[[revenue_col, "Vendor_Cost", margin_col]].sum().reset_index()
    summary[margin_pct_col] = (summary[margin_col] / summary[revenue_col]) * 100
    
    # Rename columns for display
    summary = summary.rename(columns={
        revenue_col: "Revenue",
        "Vendor_Cost": "Vendor Cost",
        margin_col: "Gross Margin",
        margin_pct_col: "Gross Margin %"
    })
    
    # Format currency columns
    for col in ["Revenue", "Vendor Cost", "Gross Margin"]:
        summary[col] = summary[col].apply(lambda x: f"${x:,.2f}")
    
    # Format percentage column
    summary["Gross Margin %"] = summary["Gross Margin %"].apply(lambda x: f"{x:.2f}%")
    
    return summary

def create_bar_chart(df, group_by, scenario=False):
    """Create bar chart for gross margin percentage."""
    if scenario:
        margin_pct_col = "Adj_Gross_Margin_Pct"
        title_suffix = " (Scenario)"
    else:
        margin_pct_col = "Gross_Margin_Pct"
        title_suffix = ""
    
    chart_data = df.groupby(group_by)[margin_pct_col].mean().reset_index()
    
    fig = px.bar(
        chart_data, 
        x=group_by, 
        y=margin_pct_col,
        title=f"Gross Margin % by {group_by}{title_suffix}",
        labels={margin_pct_col: "Gross Margin %", group_by: group_by}
    )
    
    fig.update_layout(
        xaxis_tickangle=-45,
        height=400,
        showlegend=False
    )
    
    # Configure the chart to reduce warnings
    config = {
        'displayModeBar': False,
        'staticPlot': False
    }
    
    return fig

def main():
    """Main Streamlit application."""
    
    # Title and description
    st.title("📊 AVOXI Billing Analysis Dashboard")
    st.markdown("---")
    
    # Load data
    with st.spinner("Loading data..."):
        calls_df, client_rates, vendor_rates = load_data()
        processed_df = process_billing_data(calls_df, client_rates, vendor_rates)
    
    # Scenario Analysis Controls (moved from sidebar)
    st.subheader("🎯 Scenario Analysis")
    st.markdown("Adjust rate increases to see impact on margins:")
    
    col1, col2 = st.columns(2)
    
    with col1:
        mobile_increase = st.slider(
            "Mobile Rate Increase (%)",
            min_value=0.0,
            max_value=50.0,
            value=7.0,
            step=0.5,
            format="%.1f%%"
        ) / 100
    
    with col2:
        landline_increase = st.slider(
            "Landline Rate Increase (%)",
            min_value=0.0,
            max_value=50.0,
            value=20.0,
            step=0.5,
            format="%.1f%%"
        ) / 100
    
    st.markdown("---")
    
    # Apply scenario
    scenario_df = recalc_with_rate_increase(processed_df, mobile_increase, landline_increase)
    
    # Main dashboard tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📈 Executive Summary",
        "📋 Client Analysis", 
        "🌍 Country Analysis", 
        "🏢 Vendor Analysis", 
        "📱 Number Type Analysis", 
        "📊 Raw Data"
    ])
    
    with tab1:
        st.header("📈 Executive Summary")
        
        # Key Performance Indicators (for calculations)
        current_revenue = processed_df["Client_Revenue"].sum()
        current_cost = processed_df["Vendor_Cost"].sum()
        current_margin = current_revenue - current_cost
        current_margin_pct = (current_margin / current_revenue) * 100 if current_revenue > 0 else 0
        
        scenario_revenue = scenario_df["Adj_Client_Revenue"].sum()
        scenario_cost = scenario_df["Vendor_Cost"].sum()
        scenario_margin = scenario_revenue - scenario_cost
        scenario_margin_pct = (scenario_margin / scenario_revenue) * 100 if scenario_revenue > 0 else 0
        
        # Revenue impact (for calculations)
        revenue_impact = scenario_revenue - current_revenue
        margin_impact = scenario_margin - current_margin
        
        # Key Insights
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎯 Key Opportunities")
            
            # Top profitable clients
            client_margins = processed_df.groupby("Customer").agg({
                "Client_Revenue": "sum",
                "Vendor_Cost": "sum",
                "Gross_Margin": "sum"
            }).reset_index()
            client_margins["Margin_Pct"] = (client_margins["Gross_Margin"] / client_margins["Client_Revenue"]) * 100
            top_clients = client_margins.nlargest(5, "Gross_Margin")
            
            st.write("**Top 5 Most Profitable Clients:**")
            for idx, row in top_clients.iterrows():
                st.write(f"• {row['Customer']}: ${row['Gross_Margin']:,.0f} ({row['Margin_Pct']:.1f}% margin)")
            
            # Revenue concentration
            total_revenue = client_margins["Client_Revenue"].sum()
            top_3_revenue = top_clients.head(3)["Client_Revenue"].sum()
            concentration = (top_3_revenue / total_revenue) * 100
            
            st.info(f"💡 **Insight**: Top 3 clients generate {concentration:.0f}% of total revenue")
        
        with col2:
            st.subheader("⚠️ Areas of Concern")
            
            # Unprofitable or low-margin clients
            low_margin_clients = client_margins[client_margins["Margin_Pct"] < 10].sort_values("Margin_Pct")
            
            if len(low_margin_clients) > 0:
                st.write("**Clients with <10% Profit Margin:**")
                for idx, row in low_margin_clients.iterrows():
                    if row["Margin_Pct"] < 0:
                        st.error(f"• {row['Customer']}: LOSING ${abs(row['Gross_Margin']):,.0f}")
                    else:
                        st.warning(f"• {row['Customer']}: {row['Margin_Pct']:.1f}% margin")
            else:
                st.success("✅ All clients are profitable with >10% margins")
            
            # Vendor cost analysis
            vendor_costs = processed_df.groupby("Vendor")["Vendor_Cost"].sum().sort_values(ascending=False)
            highest_cost_vendor = vendor_costs.index[0]
            highest_cost = vendor_costs.iloc[0]
            
            st.info(f"💡 **Insight**: {highest_cost_vendor} accounts for ${highest_cost:,.0f} in costs")
        
        st.markdown("---")
        
        # Target Margin Analysis
        st.subheader("🎯 Target Margin Analysis")
        
        target_margin_pct = 45.0
        current_total_cost = processed_df["Vendor_Cost"].sum()
        
        # Calculate required revenue for 45% margin
        # If margin = 45%, then cost = 55% of revenue
        # So revenue = cost / 0.55
        required_revenue = current_total_cost / (1 - target_margin_pct/100)
        required_increase = required_revenue - current_revenue
        required_increase_pct = (required_increase / current_revenue) * 100 if current_revenue > 0 else 0
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric(
                "Target: 45% Profit Margin",
                f"${required_revenue:,.0f}",
                delta=f"${required_increase:,.0f} needed"
            )
            
            if required_increase > 0:
                st.warning(f"📈 **Rate increase needed:** {required_increase_pct:.1f}% across all services")
                st.write(f"• Current margin: {current_margin_pct:.1f}%")
                st.write(f"• Target margin: {target_margin_pct:.1f}%")
                st.write(f"• Gap: {target_margin_pct - current_margin_pct:.1f} percentage points")
            else:
                st.success(f"✅ **Already exceeding 45% target!** Current: {current_margin_pct:.1f}%")
        
        with col2:
            # Calculate specific mobile/landline increases needed
            if required_increase > 0:
                # Estimate split between mobile and landline calls
                mobile_calls = processed_df[processed_df["Called From"].str.lower().str.contains("mobile", na=False)]
                landline_calls = processed_df[processed_df["Called From"].str.lower().str.contains("land", na=False)]
                
                mobile_revenue = mobile_calls["Client_Revenue"].sum()
                landline_revenue = landline_calls["Client_Revenue"].sum()
                
                if mobile_revenue > 0 and landline_revenue > 0:
                    st.info("**Alternative: Targeted Rate Increases**")
                    
                    # Option 1: Equal percentage increase
                    equal_increase = required_increase_pct
                    st.write(f"• **Option 1:** +{equal_increase:.1f}% on both mobile & landline")
                    
                    # Option 2: Higher increase on mobile (typically less price sensitive)
                    mobile_increase_alt = required_increase_pct * 1.5
                    landline_increase_alt = required_increase_pct * 0.7
                    st.write(f"• **Option 2:** +{mobile_increase_alt:.1f}% mobile, +{landline_increase_alt:.1f}% landline")
                    
                    # Option 3: Current scenario impact
                    current_scenario_revenue = scenario_df["Adj_Client_Revenue"].sum()
                    scenario_gap = required_revenue - current_scenario_revenue
                    if scenario_gap > 0:
                        additional_needed = (scenario_gap / current_scenario_revenue) * 100
                        st.write(f"• **Current scenario** gets you {((current_scenario_revenue - current_revenue)/current_revenue)*100:.1f}% of the way")
                        st.write(f"• **Additional {additional_needed:.1f}%** increase still needed")
                    else:
                        st.success(f"✅ **Current scenario exceeds 45% target!**")
        
        st.markdown("---")
        
        # Action Items
        st.subheader("🚀 Recommended Actions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.success("**Immediate Opportunities:**")
            st.write(f"• Current scenario: +{mobile_increase*100:.1f}% mobile & +{landline_increase*100:.1f}% landline")
            st.write(f"• Expected additional revenue: **${revenue_impact:,.0f}**")
            st.write(f"• Margin improvement: **{scenario_margin_pct - current_margin_pct:.1f} percentage points**")
            
            if required_increase > 0:
                if scenario_margin_pct < target_margin_pct:
                    st.write(f"• **For 45% target:** Need {required_increase_pct:.1f}% total rate increase")
                else:
                    st.write("• ✅ Current scenario achieves 45% target margin!")
            
            if len(low_margin_clients) > 0:
                st.write("• Review pricing for low-margin clients")
                st.write("• Consider renegotiating terms with unprofitable accounts")
        
        with col2:
            st.info("**Strategic Considerations:**")
            st.write("• Monitor client retention after rate increases")
            st.write("• Evaluate vendor contract renegotiation opportunities")
            st.write("• Focus growth efforts on high-margin client segments")
            if concentration > 70:
                st.write("• Diversify client base to reduce revenue concentration risk")
    
    with tab2:
        st.header("Gross Margin Analysis by Client")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Current Rates")
            current_summary = create_summary_table(processed_df, "Customer")
            st.dataframe(current_summary, width='stretch')
            
            current_chart = create_bar_chart(processed_df, "Customer")
            st.plotly_chart(current_chart, use_container_width=True, config={'displayModeBar': False})
        
        with col2:
            st.subheader(f"Scenario: +{mobile_increase*100:.1f}% Mobile, +{landline_increase*100:.1f}% Landline")
            scenario_summary = create_summary_table(scenario_df, "Customer", scenario=True)
            st.dataframe(scenario_summary, width='stretch')
            
            scenario_chart = create_bar_chart(scenario_df, "Customer", scenario=True)
            st.plotly_chart(scenario_chart, use_container_width=True, config={'displayModeBar': False})
    
    with tab3:
        st.header("Gross Margin Analysis by Country")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Current Rates")
            current_summary = create_summary_table(processed_df, "Country")
            st.dataframe(current_summary, width='stretch')
            
            current_chart = create_bar_chart(processed_df, "Country")
            st.plotly_chart(current_chart, use_container_width=True, config={'displayModeBar': False})
        
        with col2:
            st.subheader(f"Scenario: +{mobile_increase*100:.1f}% Mobile, +{landline_increase*100:.1f}% Landline")
            scenario_summary = create_summary_table(scenario_df, "Country", scenario=True)
            st.dataframe(scenario_summary, width='stretch')
            
            scenario_chart = create_bar_chart(scenario_df, "Country", scenario=True)
            st.plotly_chart(scenario_chart, use_container_width=True, config={'displayModeBar': False})
    
    with tab4:
        st.header("Gross Margin Analysis by Vendor")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Current Rates")
            current_summary = create_summary_table(processed_df, "Vendor")
            st.dataframe(current_summary, width='stretch')
            
            current_chart = create_bar_chart(processed_df, "Vendor")
            st.plotly_chart(current_chart, use_container_width=True, config={'displayModeBar': False})
        
        with col2:
            st.subheader(f"Scenario: +{mobile_increase*100:.1f}% Mobile, +{landline_increase*100:.1f}% Landline")
            scenario_summary = create_summary_table(scenario_df, "Vendor", scenario=True)
            st.dataframe(scenario_summary, width='stretch')
            
            scenario_chart = create_bar_chart(scenario_df, "Vendor", scenario=True)
            st.plotly_chart(scenario_chart, use_container_width=True, config={'displayModeBar': False})
    
    with tab5:
        st.header("Gross Margin Analysis by Number Type")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Current Rates")
            current_summary = create_summary_table(processed_df, "Number Type")
            st.dataframe(current_summary, width='stretch')
            
            current_chart = create_bar_chart(processed_df, "Number Type")
            st.plotly_chart(current_chart, use_container_width=True, config={'displayModeBar': False})
        
        with col2:
            st.subheader(f"Scenario: +{mobile_increase*100:.1f}% Mobile, +{landline_increase*100:.1f}% Landline")
            scenario_summary = create_summary_table(scenario_df, "Number Type", scenario=True)
            st.dataframe(scenario_summary, width='stretch')
            
            scenario_chart = create_bar_chart(scenario_df, "Number Type", scenario=True)
            st.plotly_chart(scenario_chart, use_container_width=True, config={'displayModeBar': False})
    
    with tab6:
        st.header("Raw Data")
        
        # Data overview
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Calls", f"{len(scenario_df):,}")
        
        with col2:
            total_revenue = scenario_df["Adj_Client_Revenue"].sum()
            st.metric("Total Revenue", f"${total_revenue:,.2f}")
        
        with col3:
            total_cost = scenario_df["Vendor_Cost"].sum()
            st.metric("Total Vendor Cost", f"${total_cost:,.2f}")
        
        with col4:
            total_margin = scenario_df["Adj_Gross_Margin"].sum()
            margin_pct = (total_margin / total_revenue) * 100 if total_revenue > 0 else 0
            st.metric("Overall Margin %", f"{margin_pct:.2f}%")
        
        st.markdown("---")
        
        # Display options
        show_scenario = st.checkbox("Show scenario columns", value=True)
        
        if show_scenario:
            display_df = scenario_df
        else:
            display_df = processed_df
        
        # Filter options
        st.subheader("Filters")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            selected_customers = st.multiselect(
                "Select Customers",
                options=display_df["Customer"].unique(),
                default=display_df["Customer"].unique()
            )
        
        with col2:
            selected_countries = st.multiselect(
                "Select Countries",
                options=display_df["Country"].unique(),
                default=display_df["Country"].unique()
            )
        
        with col3:
            selected_vendors = st.multiselect(
                "Select Vendors",
                options=display_df["Vendor"].unique(),
                default=display_df["Vendor"].unique()
            )
        
        # Apply filters
        filtered_df = display_df[
            (display_df["Customer"].isin(selected_customers)) &
            (display_df["Country"].isin(selected_countries)) &
            (display_df["Vendor"].isin(selected_vendors))
        ]
        
        st.subheader(f"Filtered Data ({len(filtered_df):,} rows)")
        st.dataframe(filtered_df, width='stretch')
        
        # Download button
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="Download filtered data as CSV",
            data=csv,
            file_name="avoxi_billing_analysis.csv",
            mime="text/csv"
        )

if __name__ == "__main__":
    main()
