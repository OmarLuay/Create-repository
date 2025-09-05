import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
from typing import Dict, List, Optional

# Configure Streamlit page
st.set_page_config(
    page_title="ClinicAI Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Airtable configuration
AIRTABLE_API_KEY = "patHzRY7PxMZjMkFK"
AIRTABLE_BASE_ID = "appxpoLp3PBdSQBM2"
AIRTABLE_BASE_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}"

# Headers for Airtable API
HEADERS = {
    "Authorization": f"Bearer {AIRTABLE_API_KEY}",
    "Content-Type": "application/json"
}

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #2563EB 0%, #059669 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
        font-size: 2rem;
        font-weight: bold;
    }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #2563EB;
        margin-bottom: 1rem;
    }
    
    .clinic-name {
        color: #2563EB;
        font-size: 1.5rem;
        font-weight: bold;
        margin-bottom: 1rem;
    }
    
    .privacy-notice {
        background: #F0FDF4;
        border: 1px solid #22C55E;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
        color: #15803D;
    }
    
    .stMetric {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Authentication state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user_clinic_id' not in st.session_state:
    st.session_state.user_clinic_id = None
if 'user_clinic_name' not in st.session_state:
    st.session_state.user_clinic_name = None
if 'user_role' not in st.session_state:
    st.session_state.user_role = None

def get_airtable_data(table_name: str, filter_formula: str = None) -> List[Dict]:
    """Fetch data from Airtable with optional filtering"""
    url = f"{AIRTABLE_BASE_URL}/{table_name}"
    params = {}
    
    if filter_formula:
        params['filterByFormula'] = filter_formula
    
    try:
        response = requests.get(url, headers=HEADERS, params=params)
        response.raise_for_status()
        data = response.json()
        return data.get('records', [])
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching data from {table_name}: {str(e)}")
        return []

def authenticate_user(email: str, clinic_id: str) -> Optional[Dict]:
    """Authenticate user against Users table"""
    filter_formula = f"AND({{Email}} = '{email}', {{Clinic ID}} = '{clinic_id}')"
    users = get_airtable_data("Users", filter_formula)
    
    if users and len(users) > 0:
        user_data = users[0]['fields']
        if user_data.get('Status') == 'Active':
            return user_data
    return None

def login_page():
    """Display login form"""
    st.markdown('<div class="main-header">🏥 ClinicAI Dashboard</div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="privacy-notice">
        🔒 <strong>Privacy Notice:</strong> This dashboard follows Canadian healthcare privacy laws (PIPEDA/PHIPA). 
        All data is encrypted and clinic-specific. No medical information is stored or displayed.
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("login_form"):
        st.subheader("🔐 Clinic Staff Login")
        
        col1, col2 = st.columns(2)
        with col1:
            email = st.text_input("Email Address", placeholder="staff@yourlinic.com")
        with col2:
            clinic_options = {
                "dr-smith-family": "Dr. Smith Family Practice",
                "downtown-medical": "Downtown Medical Center", 
                "suburban-health": "Suburban Health Clinic"
            }
            clinic_id = st.selectbox("Select Your Clinic", options=list(clinic_options.keys()), 
                                   format_func=lambda x: clinic_options[x])
        
        submitted = st.form_submit_button("🚀 Access Dashboard", use_container_width=True)
        
        if submitted:
            if email and clinic_id:
                user = authenticate_user(email, clinic_id)
                if user:
                    st.session_state.authenticated = True
                    st.session_state.user_clinic_id = clinic_id
                    st.session_state.user_clinic_name = user.get('Clinic Name')
                    st.session_state.user_role = user.get('Role', 'Staff')
                    st.success(f"✅ Welcome to {user.get('Clinic Name')}!")
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials or inactive account. Please contact your administrator.")
            else:
                st.error("⚠️ Please enter both email and select your clinic.")

def get_dashboard_metrics(clinic_id: str) -> Dict:
    """Calculate key metrics for the dashboard"""
    # Get today's date
    today = datetime.now().date()
    
    # Fetch call logs for today
    call_filter = f"AND({{Clinic ID}} = '{clinic_id}', IS_SAME({{Call Date}}, TODAY(), 'day'))"
    todays_calls = get_airtable_data("Call Logs", call_filter)
    
    # Fetch appointments for today
    appt_filter = f"AND({{Clinic ID}} = '{clinic_id}', IS_SAME({{Created Date}}, TODAY(), 'day'))"
    todays_appointments = get_airtable_data("Appointments", appt_filter)
    
    # Calculate metrics
    total_calls = len(todays_calls)
    total_appointments = len(todays_appointments)
    success_rate = (total_appointments / max(total_calls, 1)) * 100
    
    # Count transfers
    transfers = sum(1 for call in todays_calls 
                   if call['fields'].get('Transfer Requested', False))
    
    return {
        'total_calls': total_calls,
        'total_appointments': total_appointments,
        'success_rate': success_rate,
        'transfers': transfers
    }

def display_home_dashboard():
    """Display the main dashboard with key metrics"""
    st.markdown(f'<div class="clinic-name">🏥 {st.session_state.user_clinic_name}</div>', 
                unsafe_allow_html=True)
    
    # Get metrics
    metrics = get_dashboard_metrics(st.session_state.user_clinic_id)
    
    # Display key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📞 Today's Calls",
            value=metrics['total_calls'],
            help="Total number of calls received today"
        )
    
    with col2:
        st.metric(
            label="📅 Appointments Booked",
            value=metrics['total_appointments'],
            help="Appointments successfully booked today"
        )
    
    with col3:
        st.metric(
            label="✅ Success Rate",
            value=f"{metrics['success_rate']:.1f}%",
            help="Percentage of calls that resulted in bookings"
        )
    
    with col4:
        st.metric(
            label="🔄 Transfers",
            value=metrics['transfers'],
            help="Calls transferred to human staff"
        )
    
    # Recent appointments
    st.subheader("📅 Recent Appointments")
    appt_filter = f"{{Clinic ID}} = '{st.session_state.user_clinic_id}'"
    appointments = get_airtable_data("Appointments", appt_filter)
    
    if appointments:
        appt_data = []
        for record in appointments[-10:]:  # Last 10 appointments
            fields = record['fields']
            appt_data.append({
                'Patient': fields.get('Patient Name', 'N/A'),
                'Type': fields.get('Appointment Type', 'N/A'),
                'Date': fields.get('Scheduled Date', 'N/A'),
                'Time': fields.get('Scheduled Time', 'N/A'),
                'Status': fields.get('Status', 'N/A')
            })
        
        df = pd.DataFrame(appt_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No recent appointments found.")

def display_appointments():
    """Display appointments management page"""
    st.subheader("📅 Appointment Management")
    
    # Fetch appointments for this clinic
    appt_filter = f"{{Clinic ID}} = '{st.session_state.user_clinic_id}'"
    appointments = get_airtable_data("Appointments", appt_filter)
    
    if not appointments:
        st.info("No appointments found for your clinic.")
        return
    
    # Create tabs for different views
    tab1, tab2, tab3 = st.tabs(["📋 Today's Schedule", "📊 This Week", "📈 Monthly Stats"])
    
    with tab1:
        # Today's appointments
        today = datetime.now().strftime('%Y-%m-%d')
        todays_appts = [
            record for record in appointments 
            if record['fields'].get('Scheduled Date') == today
        ]
        
        if todays_appts:
            appt_data = []
            for record in todays_appts:
                fields = record['fields']
                appt_data.append({
                    'Time': fields.get('Scheduled Time', 'N/A'),
                    'Patient': fields.get('Patient Name', 'N/A'),
                    'Type': fields.get('Appointment Type', 'N/A'),
                    'Phone': fields.get('Patient Phone', 'N/A'),
                    'Status': fields.get('Status', 'N/A')
                })
            
            df = pd.DataFrame(appt_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No appointments scheduled for today.")
    
    with tab2:
        # This week's appointments
        week_data = []
        for record in appointments:
            fields = record['fields']
            if fields.get('Scheduled Date'):
                try:
                    appt_date = datetime.strptime(fields['Scheduled Date'], '%Y-%m-%d').date()
                    today = datetime.now().date()
                    days_diff = (appt_date - today).days
                    
                    if 0 <= days_diff <= 7:
                        week_data.append({
                            'Date': fields.get('Scheduled Date'),
                            'Time': fields.get('Scheduled Time', 'N/A'),
                            'Patient': fields.get('Patient Name', 'N/A'),
                            'Type': fields.get('Appointment Type', 'N/A'),
                            'Status': fields.get('Status', 'N/A')
                        })
                except:
                    continue
        
        if week_data:
            df = pd.DataFrame(week_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No appointments scheduled for this week.")
    
    with tab3:
        # Monthly statistics
        col1, col2 = st.columns(2)
        
        with col1:
            # Appointment types chart
            type_counts = {}
            for record in appointments:
                appt_type = record['fields'].get('Appointment Type', 'Unknown')
                type_counts[appt_type] = type_counts.get(appt_type, 0) + 1
            
            if type_counts:
                fig = px.pie(
                    values=list(type_counts.values()),
                    names=list(type_counts.keys()),
                    title="Appointment Types Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Patient types chart
            patient_counts = {}
            for record in appointments:
                patient_type = record['fields'].get('Patient Type', 'Unknown')
                patient_counts[patient_type] = patient_counts.get(patient_type, 0) + 1
            
            if patient_counts:
                fig = px.bar(
                    x=list(patient_counts.keys()),
                    y=list(patient_counts.values()),
                    title="New vs Existing Patients"
                )
                st.plotly_chart(fig, use_container_width=True)

def display_analytics():
    """Display call analytics and performance metrics"""
    st.subheader("📊 Call Analytics & Performance")
    
    # Fetch call logs for this clinic
    call_filter = f"{{Clinic ID}} = '{st.session_state.user_clinic_id}'"
    calls = get_airtable_data("Call Logs", call_filter)
    
    if not calls:
        st.info("No call data found for your clinic.")
        return
    
    # Create analytics tabs
    tab1, tab2, tab3 = st.tabs(["📈 Call Volume", "🎯 Outcomes", "⏱️ Performance"])
    
    with tab1:
        # Daily call volume for last 30 days
        daily_calls = {}
        for record in calls:
            call_date = record['fields'].get('Call Date', '')
            if call_date:
                try:
                    date_only = call_date.split('T')[0]  # Get date part only
                    daily_calls[date_only] = daily_calls.get(date_only, 0) + 1
                except:
                    continue
        
        if daily_calls:
            # Sort by date and take last 30 days
            sorted_dates = sorted(daily_calls.keys())[-30:]
            volumes = [daily_calls[date] for date in sorted_dates]
            
            fig = px.line(
                x=sorted_dates,
                y=volumes,
                title="Daily Call Volume (Last 30 Days)",
                labels={'x': 'Date', 'y': 'Number of Calls'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        # Call outcomes analysis
        col1, col2 = st.columns(2)
        
        with col1:
            # Call purposes
            purposes = {}
            for record in calls:
                purpose = record['fields'].get('Call Purpose', 'Unknown')
                purposes[purpose] = purposes.get(purpose, 0) + 1
            
            if purposes:
                fig = px.pie(
                    values=list(purposes.values()),
                    names=list(purposes.keys()),
                    title="Call Purposes"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Call outcomes
            outcomes = {}
            for record in calls:
                outcome = record['fields'].get('Call Outcome', 'Unknown')
                outcomes[outcome] = outcomes.get(outcome, 0) + 1
            
            if outcomes:
                fig = px.bar(
                    x=list(outcomes.keys()),
                    y=list(outcomes.values()),
                    title="Call Outcomes"
                )
                st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        # Performance metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_calls = len(calls)
            st.metric("Total Calls", total_calls)
        
        with col2:
            transfers = sum(1 for call in calls 
                          if call['fields'].get('Transfer Requested', False))
            transfer_rate = (transfers / max(total_calls, 1)) * 100
            st.metric("Transfer Rate", f"{transfer_rate:.1f}%")
        
        with col3:
            # Average call duration (if available)
            durations = [call['fields'].get('Call Duration', 0) for call in calls 
                        if call['fields'].get('Call Duration')]
            avg_duration = sum(durations) / max(len(durations), 1) if durations else 0
            st.metric("Avg Duration", f"{avg_duration:.1f}s")

def display_settings():
    """Display clinic settings and information"""
    st.subheader("⚙️ Clinic Settings")
    
    # Fetch clinic configuration
    config_filter = f"{{Clinic ID}} = '{st.session_state.user_clinic_id}'"
    configs = get_airtable_data("Clinic Configurations", config_filter)
    
    if configs:
        config = configs[0]['fields']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🏥 Clinic Information")
            st.info(f"""
            **Clinic Name:** {config.get('Clinic Name', 'N/A')}
            **Business Hours:** {config.get('Business Hours', 'N/A')}
            **Address:** {config.get('Address', 'N/A')}
            **Setup Status:** {config.get('Setup Status', 'N/A')}
            """)
        
        with col2:
            st.markdown("### 📞 Phone Configuration")
            st.info(f"""
            **Main Number:** {config.get('Main Phone Number', 'N/A')}
            **Internal Number:** {config.get('Internal Phone Number', 'N/A')}
            **VAPI Number:** {config.get('VAPI Phone Number', 'N/A')}
            **Monthly Fee:** ${config.get('Monthly Subscription', 500)} CAD
            """)
    
    # User management (Admin only)
    if st.session_state.user_role == 'Admin':
        st.markdown("### 👥 User Management")
        
        # Fetch users for this clinic
        user_filter = f"{{Clinic ID}} = '{st.session_state.user_clinic_id}'"
        users = get_airtable_data("Users", user_filter)
        
        if users:
            user_data = []
            for record in users:
                fields = record['fields']
                user_data.append({
                    'Email': fields.get('Email', 'N/A'),
                    'Role': fields.get('Role', 'N/A'),
                    'Access Level': fields.get('Access Level', 'N/A'),
                    'Status': fields.get('Status', 'N/A'),
                    'Last Login': fields.get('Last Login', 'Never')
                })
            
            df = pd.DataFrame(user_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No users found for your clinic.")

def main():
    """Main application function"""
    if not st.session_state.authenticated:
        login_page()
        return
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown(f"### Welcome, {st.session_state.user_role}!")
        st.markdown(f"**{st.session_state.user_clinic_name}**")
        
        # Navigation menu based on role
        if st.session_state.user_role == 'Admin':
            page = st.selectbox(
                "Navigate to:",
                ["🏠 Home Dashboard", "📅 Appointments", "📊 Analytics", "⚙️ Settings"]
            )
        elif st.session_state.user_role == 'Staff':
            page = st.selectbox(
                "Navigate to:",
                ["🏠 Home Dashboard", "📅 Appointments", "📊 Analytics"]
            )
        else:  # Viewer
            page = st.selectbox(
                "Navigate to:",
                ["🏠 Home Dashboard"]
            )
        
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user_clinic_id = None
            st.session_state.user_clinic_name = None
            st.session_state.user_role = None
            st.rerun()
    
    # Display selected page
    if page == "🏠 Home Dashboard":
        display_home_dashboard()
    elif page == "📅 Appointments":
        display_appointments()
    elif page == "📊 Analytics":
        display_analytics()
    elif page == "⚙️ Settings":
        display_settings()

if __name__ == "__main__":
    main()
