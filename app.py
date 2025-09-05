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
    page_title="ClinicAI - AI Receptionist Platform",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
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

# Modern Professional CSS
st.markdown("""
<style>
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Global styling */
    .main {
        padding: 0 !important;
    }
    
    /* Landing page hero section */
    .hero-section {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 4rem 2rem;
        color: white;
        text-align: center;
        margin: -1rem -1rem 2rem -1rem;
    }
    
    .hero-title {
        font-size: 3.5rem;
        font-weight: 800;
        margin-bottom: 1rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .hero-subtitle {
        font-size: 1.3rem;
        margin-bottom: 2rem;
        opacity: 0.9;
    }
    
    /* Feature cards */
    .feature-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        text-align: center;
        margin: 1rem 0;
        border: 1px solid #e1e5e9;
        transition: transform 0.3s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 40px rgba(0,0,0,0.15);
    }
    
    .feature-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
    }
    
    /* Dashboard styling */
    .dashboard-header {
        background: linear-gradient(90deg, #2563EB 0%, #059669 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .clinic-name {
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .clinic-subtitle {
        font-size: 1.1rem;
        opacity: 0.9;
    }
    
    /* Metric cards */
    .metric-container {
        display: flex;
        gap: 1rem;
        margin: 2rem 0;
    }
    
    .metric-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.08);
        flex: 1;
        text-align: center;
        border-left: 5px solid #2563EB;
    }
    
    .metric-value {
        font-size: 3rem;
        font-weight: 800;
        color: #2563EB;
        margin-bottom: 0.5rem;
    }
    
    .metric-label {
        font-size: 1.1rem;
        color: #64748b;
        font-weight: 600;
    }
    
    /* Login form */
    .login-container {
        max-width: 400px;
        margin: 3rem auto;
        background: white;
        padding: 3rem;
        border-radius: 20px;
        box-shadow: 0 20px 40px rgba(0,0,0,0.1);
    }
    
    .login-title {
        text-align: center;
        font-size: 2rem;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 2rem;
    }
    
    /* Admin panel */
    .admin-header {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .admin-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.08);
        margin: 1rem 0;
        border-left: 5px solid #f5576c;
    }
    
    /* Navigation */
    .nav-pills {
        background: #f8fafc;
        padding: 1rem;
        border-radius: 15px;
        margin-bottom: 2rem;
    }
    
    /* Tables */
    .dataframe {
        border: none !important;
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 5px 15px rgba(0,0,0,0.08);
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #2563EB 0%, #059669 100%);
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.75rem 2rem;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 20px rgba(0,0,0,0.2);
    }
    
    /* Privacy notice */
    .privacy-notice {
        background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 2rem 0;
        border-left: 5px solid #059669;
    }
    
    /* Success messages */
    .success-message {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        border-radius: 10px;
        padding: 1rem;
        border-left: 5px solid #28a745;
        margin: 1rem 0;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .hero-title {
            font-size: 2.5rem;
        }
        
        .metric-container {
            flex-direction: column;
        }
        
        .feature-card {
            margin: 0.5rem 0;
        }
    }
</style>
""", unsafe_allow_html=True)

# Session state initialization
if 'page' not in st.session_state:
    st.session_state.page = 'home'
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user_clinic_id' not in st.session_state:
    st.session_state.user_clinic_id = None
if 'user_clinic_name' not in st.session_state:
    st.session_state.user_clinic_name = None
if 'user_role' not in st.session_state:
    st.session_state.user_role = None
if 'user_email' not in st.session_state:
    st.session_state.user_email = None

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

def create_airtable_record(table_name: str, fields: dict) -> bool:
    """Create a new record in Airtable"""
    url = f"{AIRTABLE_BASE_URL}/{table_name}"
    data = {"records": [{"fields": fields}]}
    
    try:
        response = requests.post(url, headers=HEADERS, json=data)
        response.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        st.error(f"Error creating record: {str(e)}")
        return False

def authenticate_user(email: str, clinic_id: str) -> Optional[Dict]:
    """Authenticate user against Users table"""
    filter_formula = f"AND({{Email}} = '{email}', {{Clinic ID}} = '{clinic_id}')"
    users = get_airtable_data("Users", filter_formula)
    
    if users and len(users) > 0:
        user_data = users[0]['fields']
        if user_data.get('Status') == 'Active':
            return user_data
    return None

def show_home_page():
    """Display the landing/home page"""
    # Hero section
    st.markdown("""
    <div class="hero-section">
        <div class="hero-title">🏥 ClinicAI</div>
        <div class="hero-subtitle">AI-Powered Receptionist Platform for Canadian Medical Clinics</div>
        <p style="font-size: 1.1rem; margin-top: 2rem;">
            Revolutionize your clinic's phone system with our intelligent AI receptionist.<br/>
            Book appointments, handle calls, and manage patient interactions 24/7.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Navigation buttons
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🔐 Clinic Login", use_container_width=True):
                st.session_state.page = 'login'
                st.rerun()
        with col_b:
            if st.button("👑 Admin Portal", use_container_width=True):
                st.session_state.page = 'admin_login'
                st.rerun()
    
    # Features section
    st.markdown("## 🚀 Why Choose ClinicAI?")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📞</div>
            <h3>AI Phone System</h3>
            <p>Handle unlimited calls simultaneously with natural conversation AI that books appointments and answers questions.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📅</div>
            <h3>Smart Scheduling</h3>
            <p>Automatic appointment booking with Cal.com integration. Real-time calendar management and SMS confirmations.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🔐</div>
            <h3>Privacy Compliant</h3>
            <p>PIPEDA/PHIPA compliant with minimal data collection. No medical information stored, just essential booking details.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Pricing section
    st.markdown("## 💰 Simple Pricing")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div class="feature-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
            <div class="feature-icon">💎</div>
            <h2>$500 CAD/month</h2>
            <p style="margin: 1rem 0;">
                ✅ Unlimited calls and appointments<br/>
                ✅ Multi-language support<br/>
                ✅ Real-time analytics dashboard<br/>
                ✅ Cal.com & SMS integration<br/>
                ✅ 24/7 AI receptionist<br/>
                ✅ Canadian privacy compliance
            </p>
            <p><strong>One-time setup fee applies</strong></p>
        </div>
        """, unsafe_allow_html=True)
    
    # Privacy notice
    st.markdown("""
    <div class="privacy-notice">
        <h4>🔒 Privacy & Compliance</h4>
        <p>ClinicAI is designed specifically for Canadian healthcare providers. We follow PIPEDA and PHIPA regulations, 
        collecting only essential appointment booking information. No medical history, symptoms, or health conditions 
        are stored. Your clinic's data is completely isolated and secure.</p>
    </div>
    """, unsafe_allow_html=True)

def show_login_page():
    """Display clinic login page"""
    # Back button
    if st.button("← Back to Home"):
        st.session_state.page = 'home'
        st.rerun()
    
    st.markdown("""
    <div class="login-container">
        <div class="login-title">🏥 Clinic Dashboard Login</div>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("clinic_login_form"):
        st.subheader("Access Your Clinic Dashboard")
        
        email = st.text_input("📧 Email Address", placeholder="staff@yourlinic.com")
        
        # Get available clinics from database
        clinic_configs = get_airtable_data("Clinic Configurations")
        clinic_options = {}
        for config in clinic_configs:
            fields = config['fields']
            clinic_id = fields.get('Clinic ID')
            clinic_name = fields.get('Clinic Name')
            if clinic_id and clinic_name:
                clinic_options[clinic_id] = clinic_name
        
        if not clinic_options:
            clinic_options = {
                "dr-smith-family": "Dr. Smith Family Practice",
                "downtown-medical": "Downtown Medical Center",
                "suburban-health": "Suburban Health Clinic"
            }
        
        clinic_id = st.selectbox(
            "🏥 Select Your Clinic", 
            options=list(clinic_options.keys()),
            format_func=lambda x: clinic_options[x]
        )
        
        submitted = st.form_submit_button("🚀 Access Dashboard", use_container_width=True)
        
        if submitted:
            if email and clinic_id:
                user = authenticate_user(email, clinic_id)
                if user:
                    st.session_state.authenticated = True
                    st.session_state.user_clinic_id = clinic_id
                    st.session_state.user_clinic_name = user.get('Clinic Name')
                    st.session_state.user_role = user.get('Role', 'Staff')
                    st.session_state.user_email = email
                    st.session_state.page = 'dashboard'
                    
                    st.markdown("""
                    <div class="success-message">
                        ✅ Login successful! Welcome to your clinic dashboard.
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials or inactive account. Please contact your administrator.")
            else:
                st.error("⚠️ Please enter both email and select your clinic.")

def show_admin_login():
    """Display admin login page"""
    # Back button
    if st.button("← Back to Home"):
        st.session_state.page = 'home'
        st.rerun()
    
    st.markdown("""
    <div class="admin-header">
        <h1>👑 ClinicAI Admin Portal</h1>
        <p>Manage clinics, users, and system configuration</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("admin_login_form"):
        st.subheader("🔐 Administrator Login")
        
        admin_email = st.text_input("📧 Admin Email", placeholder="admin@clinicai.com")
        admin_password = st.text_input("🔑 Admin Password", type="password")
        
        submitted = st.form_submit_button("🚀 Access Admin Panel", use_container_width=True)
        
        if submitted:
            # Simple admin authentication (you can enhance this)
            if admin_email == "admin@clinicai.com" and admin_password == "ClinicAI2024!":
                st.session_state.authenticated = True
                st.session_state.user_role = 'Super Admin'
                st.session_state.user_email = admin_email
                st.session_state.page = 'admin_panel'
                
                st.success("✅ Admin login successful!")
                st.rerun()
            else:
                st.error("❌ Invalid admin credentials.")

def show_admin_panel():
    """Display admin management panel"""
    st.markdown("""
    <div class="admin-header">
        <h1>👑 ClinicAI Admin Panel</h1>
        <p>Welcome, Super Administrator</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Logout button
    if st.button("🚪 Logout", key="admin_logout"):
        st.session_state.authenticated = False
        st.session_state.page = 'home'
        st.rerun()
    
    # Admin navigation
    admin_tab = st.selectbox(
        "📋 Admin Functions",
        ["📊 System Overview", "🏥 Manage Clinics", "👥 Manage Users", "📈 Analytics"]
    )
    
    if admin_tab == "📊 System Overview":
        show_system_overview()
    elif admin_tab == "🏥 Manage Clinics":
        show_clinic_management()
    elif admin_tab == "👥 Manage Users":
        show_user_management()
    elif admin_tab == "📈 Analytics":
        show_system_analytics()

def show_system_overview():
    """Show system overview for admin"""
    st.subheader("📊 System Overview")
    
    # Get system stats
    clinics = get_airtable_data("Clinic Configurations")
    users = get_airtable_data("Users")
    calls = get_airtable_data("Call Logs")
    appointments = get_airtable_data("Appointments")
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">{}</div>
            <div class="metric-label">Active Clinics</div>
        </div>
        """.format(len(clinics)), unsafe_allow_html=True)
    
    with col2:
        active_users = len([u for u in users if u['fields'].get('Status') == 'Active'])
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">{}</div>
            <div class="metric-label">Active Users</div>
        </div>
        """.format(active_users), unsafe_allow_html=True)
    
    with col3:
        today = datetime.now().date()
        today_calls = len([c for c in calls if c['fields'].get('Call Date', '').startswith(str(today))])
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">{}</div>
            <div class="metric-label">Today's Calls</div>
        </div>
        """.format(today_calls), unsafe_allow_html=True)
    
    with col4:
        today_appointments = len([a for a in appointments if a['fields'].get('Created Date', '').startswith(str(today))])
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">{}</div>
            <div class="metric-label">Today's Bookings</div>
        </div>
        """.format(today_appointments), unsafe_allow_html=True)

def show_clinic_management():
    """Show clinic management interface"""
    st.subheader("🏥 Clinic Management")
    
    tab1, tab2 = st.tabs(["📋 View Clinics", "➕ Add New Clinic"])
    
    with tab1:
        clinics = get_airtable_data("Clinic Configurations")
        
        if clinics:
            clinic_data = []
            for clinic in clinics:
                fields = clinic['fields']
                clinic_data.append({
                    'Clinic ID': fields.get('Clinic ID', 'N/A'),
                    'Clinic Name': fields.get('Clinic Name', 'N/A'),
                    'Main Phone': fields.get('Main Phone Number', 'N/A'),
                    'Status': fields.get('Setup Status', 'N/A'),
                    'Monthly Fee': f"${fields.get('Monthly Subscription', 500)} CAD"
                })
            
            df = pd.DataFrame(clinic_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No clinics found.")
    
    with tab2:
        with st.form("add_clinic_form"):
            st.subheader("➕ Add New Clinic")
            
            col1, col2 = st.columns(2)
            
            with col1:
                clinic_id = st.text_input("Clinic ID (unique)", placeholder="downtown-medical")
                clinic_name = st.text_input("Clinic Name", placeholder="Downtown Medical Center")
                main_phone = st.text_input("Main Phone Number", placeholder="+1-416-555-0123")
                internal_phone = st.text_input("Internal Phone Number", placeholder="+1-416-555-0124")
            
            with col2:
                business_hours = st.text_input("Business Hours", placeholder="Monday-Friday 9AM-5PM")
                address = st.text_area("Address", placeholder="123 Main St, Toronto, ON")
                monthly_fee = st.number_input("Monthly Subscription (CAD)", value=500.00)
            
            submitted = st.form_submit_button("🚀 Create Clinic", use_container_width=True)
            
            if submitted:
                if clinic_id and clinic_name and main_phone and internal_phone:
                    clinic_fields = {
                        'Clinic ID': clinic_id,
                        'Clinic Name': clinic_name,
                        'Main Phone Number': main_phone,
                        'Internal Phone Number': internal_phone,
                        'Business Hours': business_hours,
                        'Address': address,
                        'Monthly Subscription': monthly_fee,
                        'Setup Status': 'Setup In Progress',
                        'Setup Date': datetime.now().strftime('%Y-%m-%d'),
                        'Privacy Policy Acknowledged': True
                    }
                    
                    if create_airtable_record("Clinic Configurations", clinic_fields):
                        st.success(f"✅ Clinic '{clinic_name}' created successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Failed to create clinic. Please try again.")
                else:
                    st.error("⚠️ Please fill in all required fields.")

def show_user_management():
    """Show user management interface"""
    st.subheader("👥 User Management")
    
    tab1, tab2 = st.tabs(["📋 View Users", "➕ Add New User"])
    
    with tab1:
        users = get_airtable_data("Users")
        
        if users:
            user_data = []
            for user in users:
                fields = user['fields']
                user_data.append({
                    'Email': fields.get('Email', 'N/A'),
                    'Clinic Name': fields.get('Clinic Name', 'N/A'),
                    'Role': fields.get('Role', 'N/A'),
                    'Status': fields.get('Status', 'N/A')
                })
            
            df = pd.DataFrame(user_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No users found.")
    
    with tab2:
        with st.form("add_user_form"):
            st.subheader("➕ Add New User")
            
            # Get clinic options
            clinics = get_airtable_data("Clinic Configurations")
            clinic_options = {}
            for clinic in clinics:
                fields = clinic['fields']
                clinic_id = fields.get('Clinic ID')
                clinic_name = fields.get('Clinic Name')
                if clinic_id and clinic_name:
                    clinic_options[clinic_id] = clinic_name
            
            col1, col2 = st.columns(2)
            
            with col1:
                user_email = st.text_input("Email Address", placeholder="staff@clinic.com")
                user_clinic_id = st.selectbox(
                    "Clinic", 
                    options=list(clinic_options.keys()),
                    format_func=lambda x: clinic_options.get(x, x)
                )
                user_role = st.selectbox("Role", ["Admin", "Staff", "Viewer"])
            
            with col2:
                user_access = st.selectbox("Access Level", ["Full", "Read-only"])
                user_status = st.selectbox("Status", ["Active", "Inactive", "Pending"])
            
            submitted = st.form_submit_button("🚀 Create User", use_container_width=True)
            
            if submitted:
                if user_email and user_clinic_id:
                    user_fields = {
                        'Email': user_email,
                        'Clinic ID': user_clinic_id,
                        'Clinic Name': clinic_options.get(user_clinic_id, user_clinic_id),
                        'Role': user_role,
                        'Access Level': user_access,
                        'Status': user_status,
                        'Created Date': datetime.now().strftime('%Y-%m-%d')
                    }
                    
                    if create_airtable_record("Users", user_fields):
                        st.success(f"✅ User '{user_email}' created successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Failed to create user. Please try again.")
                else:
                    st.error("⚠️ Please fill in all required fields.")

def show_system_analytics():
    """Show system-wide analytics"""
    st.subheader("📈 System Analytics")
    
    # Get data
    calls = get_airtable_data("Call Logs")
    appointments = get_airtable_data("Appointments")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📞 Call Volume by Clinic**")
        if calls:
            clinic_calls = {}
            for call in calls:
                clinic_name = call['fields'].get('Clinic Name', 'Unknown')
                clinic_calls[clinic_name] = clinic_calls.get(clinic_name, 0) + 1
            
            fig = px.bar(
                x=list(clinic_calls.keys()),
                y=list(clinic_calls.values()),
                title="Total Calls by Clinic"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("**📅 Appointments by Clinic**")
        if appointments:
            clinic_appointments = {}
            for appointment in appointments:
                clinic_name = appointment['fields'].get('Clinic Name', 'Unknown')
                clinic_appointments[clinic_name] = clinic_appointments.get(clinic_name, 0) + 1
            
            fig = px.pie(
                values=list(clinic_appointments.values()),
                names=list(clinic_appointments.keys()),
                title="Appointments Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)

def show_dashboard():
    """Display clinic dashboard"""
    st.markdown(f"""
    <div class="dashboard-header">
        <div class="clinic-name">🏥 {st.session_state.user_clinic_name}</div>
        <div class="clinic-subtitle">Welcome back, {st.session_state.user_role}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Logout button
    if st.button("🚪 Logout"):
        st.session_state.authenticated = False
        st.session_state.page = 'home'
        st.rerun()
    
    # Get metrics for this clinic
    clinic_filter = f"{{Clinic ID}} = '{st.session_state.user_clinic_id}'"
    
    calls = get_airtable_data("Call Logs", clinic_filter)
    appointments = get_airtable_data("Appointments", clinic_filter)
    
    today = datetime.now().strftime('%Y-%m-%d')
    today_calls = [c for c in calls if c['fields'].get('Call Date', '').startswith(today)]
    today_appointments = [a for a in appointments if a['fields'].get('Created Date', '').startswith(today)]
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(today_calls)}</div>
            <div class="metric-label">Today's Calls</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(today_appointments)}</div>
            <div class="metric-label">Appointments Booked</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        success_rate = (len(today_appointments) / max(len(today_calls), 1)) * 100
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{success_rate:.1f}%</div>
            <div class="metric-label">Success Rate</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        transfers = len([c for c in today_calls if c['fields'].get('Transfer Requested', False)])
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{transfers}</div>
            <div class="metric-label">Transfers</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Recent appointments
    st.subheader("📅 Recent Appointments")
    if appointments:
        appt_data = []
        for record in appointments[-10:]:
            fields = record['fields']
            appt_data.append({
                'Patient': fields.get('Patient Name', 'N/A'),
                'Type': fields.get('Appointment Type', 'N/A'),
                'Date': fields.get('Scheduled Date', 'N/A'),
                'Status': fields.get('Status', 'N/A')
            })
        
        df = pd.DataFrame(appt_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No recent appointments found.")

def main():
    """Main application function"""
    # Route to appropriate page
    if st.session_state.page == 'home':
        show_home_page()
    elif st.session_state.page == 'login':
        show_login_page()
    elif st.session_state.page == 'admin_login':
        show_admin_login()
    elif st.session_state.page == 'admin_panel' and st.session_state.authenticated and st.session_state.user_role == 'Super Admin':
        show_admin_panel()
    elif st.session_state.page == 'dashboard' and st.session_state.authenticated:
        show_dashboard()
    else:
        # Default to home if invalid state
        st.session_state.page = 'home'
        show_home_page()

if __name__ == "__main__":
    main()
