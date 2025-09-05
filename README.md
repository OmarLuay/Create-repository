# ClinicAI Streamlit Dashboard

A professional, multi-clinic dashboard for managing AI receptionist analytics and appointments.

## 🚀 Features

### 🏠 Home Dashboard
- **Real-time metrics:** Today's calls, appointments, success rate
- **Live data sync** with Airtable
- **Recent appointments** overview
- **Professional medical design**

### 📅 Appointment Management
- **Today's schedule** with patient details
- **Weekly overview** of upcoming appointments
- **Monthly statistics** and trends
- **Privacy-compliant** data display (first name + last initial only)

### 📊 Call Analytics
- **Daily call volume** charts (last 30 days)
- **Call purpose analysis** (pie charts)
- **Performance metrics** and transfer rates
- **Interactive visualizations** with Plotly

### ⚙️ Settings & Configuration
- **Clinic information** display
- **User management** (Admin only)
- **Phone system configuration**
- **Subscription status**

## 🔐 Security Features

### Multi-Clinic Isolation
- **Automatic data filtering** by Clinic ID
- **Role-based permissions** (Admin/Staff/Viewer)
- **Secure authentication** with Airtable Users table
- **Session management** with auto-logout

### Privacy Compliance (PIPEDA/PHIPA)
- **Minimal data display** (no medical information)
- **Partial phone numbers** (***-***-XXXX format)
- **First name + last initial** only for patients
- **Audit trail** capabilities

## 🎨 Design

### Professional Healthcare Theme
- **Medical color scheme** (blues and greens)
- **Clean, modern interface**
- **Mobile-responsive** design
- **Enterprise-grade** appearance

### User Experience
- **Intuitive navigation**
- **Fast loading** with efficient API calls
- **Interactive charts** and tables
- **Accessibility** considerations

## 📱 Mobile Support

- **Responsive design** for tablets and phones
- **Touch-friendly** interface
- **Optimized charts** for mobile viewing
- **Fast performance** on all devices

## 🏥 Multi-Clinic Support

### Supported Clinics
1. **Dr. Smith Family Practice** (`dr-smith-family`)
2. **Downtown Medical Center** (`downtown-medical`)
3. **Suburban Health Clinic** (`suburban-health`)

### User Roles
- **Admin:** Full access to all features and user management
- **Staff:** Access to dashboard, appointments, and analytics
- **Viewer:** Read-only access to dashboard overview

## 🔧 Technical Details

### Tech Stack
- **Streamlit:** Web framework for rapid development
- **Plotly:** Interactive charts and visualizations
- **Pandas:** Data manipulation and analysis
- **Requests:** API communication with Airtable

### Data Source
- **Airtable API:** Real-time data synchronization
- **Tables:** Users, Appointments, Call Logs, Clinic Configurations
- **Security:** Bearer token authentication

### Performance
- **Efficient API calls** with smart filtering
- **Cached data** where appropriate
- **Optimized queries** for fast loading
- **Error handling** for reliability

## 🚀 Deployment

### Streamlit Cloud (Recommended)
1. **Push to GitHub repository**
2. **Connect to Streamlit Cloud**
3. **Deploy with one click**
4. **Free hosting** with custom domain support

### Local Development
```bash
pip install -r requirements.txt
streamlit run app.py
```

## 🎯 Usage

### For Clinic Staff
1. **Login** with email and clinic selection
2. **View dashboard** with real-time metrics
3. **Check appointments** and schedules
4. **Analyze performance** with charts
5. **Manage settings** (Admin only)

### For Administrators
- **Add new users** to Airtable Users table
- **Configure clinic settings** in Clinic Configurations
- **Monitor system usage** across all clinics
- **Generate reports** and analytics

## 🔄 Data Flow

```
Airtable Database
       ↓
   API Calls
       ↓
Streamlit Dashboard
       ↓
  User Interface
       ↓
Clinic Staff Access
```

## 📊 Analytics Capabilities

### Call Metrics
- **Daily volume trends**
- **Peak hour analysis**
- **Purpose distribution**
- **Success rate tracking**

### Appointment Insights
- **Booking patterns**
- **New vs existing patients**
- **Appointment type preferences**
- **Cancellation rates**

### Performance Monitoring
- **AI effectiveness**
- **Transfer rates**
- **Response times**
- **User engagement**

This dashboard provides enterprise-grade functionality at a fraction of the cost of traditional solutions, with the flexibility and security needed for multi-clinic healthcare operations.
