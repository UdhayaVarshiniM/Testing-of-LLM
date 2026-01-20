
import streamlit as st
import pandas as pd
import os
import json
import time
from datetime import datetime
from dotenv import load_dotenv
import plotly.express as px
import plotly.graph_objects as go
import io

# Load environment variables
load_dotenv()

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="LLM TestFlow | Test Case Generator",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("## TestFlow AI")
    st.markdown("### Test Case Management Platform")
    st.markdown("---")
    
    # Configuration
    st.markdown("**Configuration**")
    api_key_status = "✅ Configured" if os.getenv("OPENAI_API_KEY") else "❌ Not Configured"
    st.markdown(f"API Status: {api_key_status}")
    
    # Settings
    st.markdown("**Settings**")
    auto_validate = st.checkbox("Auto-validate test cases", value=True)
    enable_analytics = st.checkbox("Enable analytics", value=True)
    
    # Quick Templates
    st.markdown("**Quick Templates**")
    preset = st.selectbox(
        "Select template",
        ["Select...", "Login/Authentication", "Payment Processing", "User Registration", 
         "Password Reset", "Profile Management"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # Metrics
    st.markdown("**Session Metrics**")
    
    if 'metrics' not in st.session_state:
        st.session_state.metrics = {"total_cases": 0, "validation_score": 0}
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Test Cases", st.session_state.metrics["total_cases"])
    with col2:
        st.metric("Quality", f"{st.session_state.metrics['validation_score']}%")
    
    st.markdown("---")
    st.caption("TestFlow AI v2.1")

# ---------- HEADER ----------
st.title("TestFlow AI")
st.markdown("**Enterprise Test Case Generation with AI-Powered Validation**")
st.markdown("---")

# ---------- TEST CASE GENERATION ----------
def generate_test_cases(requirement_text):
    """Generate test cases based on requirement"""
    requirement_text = requirement_text.lower()
    
    # Determine requirement type
    if "login" in requirement_text or "authenticate" in requirement_text:
        requirement_type = "login"
    elif "payment" in requirement_text or "checkout" in requirement_text or "pay" in requirement_text:
        requirement_type = "payment"
    elif "signup" in requirement_text or "register" in requirement_text:
        requirement_type = "registration"
    elif "reset" in requirement_text or "forgot" in requirement_text or "password" in requirement_text:
        requirement_type = "password_reset"
    elif "profile" in requirement_text or "update" in requirement_text:
        requirement_type = "profile"
    else:
        requirement_type = "generic"
    
    # Test case templates
    templates = {
        "login": [
            {
                "test_id": "TC-AUTH-001",
                "test_type": "Functional",
                "category": "Positive",
                "priority": "High",
                "scenario": "Successful login with valid credentials",
                "description": "Verify user can login with correct email and password",
                "preconditions": "User account exists and is active",
                "test_steps": "1. Navigate to login page\n2. Enter valid email address\n3. Enter valid password\n4. Click login button",
                "expected_result": "User redirected to dashboard\nWelcome message displayed\nSession cookie set",
                "test_data": "Email: test.user@company.com\nPassword: SecurePass123!",
                "automation_ready": "Yes",
                "estimated_time": "2 minutes"
            },
            {
                "test_id": "TC-AUTH-002",
                "test_type": "Functional",
                "category": "Negative",
                "priority": "High",
                "scenario": "Login with invalid credentials",
                "description": "Verify system handles incorrect credentials",
                "preconditions": "User account exists",
                "test_steps": "1. Navigate to login page\n2. Enter valid email\n3. Enter wrong password\n4. Click login button",
                "expected_result": "Error message displayed\nUser stays on login page",
                "test_data": "Email: test.user@company.com\nPassword: WrongPass456",
                "automation_ready": "Yes",
                "estimated_time": "2 minutes"
            }
        ],
        "registration": [
            {
                "test_id": "TC-REG-001",
                "test_type": "Functional",
                "category": "Positive",
                "priority": "High",
                "scenario": "New user registration",
                "description": "Complete registration with valid information",
                "preconditions": "Registration page accessible",
                "test_steps": "1. Navigate to registration page\n2. Fill all required fields\n3. Accept terms and conditions\n4. Submit registration",
                "expected_result": "Account created successfully\nConfirmation message displayed\nVerification email sent",
                "test_data": "Email: new.user@test.com\nPassword: StrongPass@123\nPhone: +1234567890",
                "automation_ready": "Yes",
                "estimated_time": "3 minutes"
            },
            {
                "test_id": "TC-REG-002",
                "test_type": "Functional",
                "category": "Negative",
                "priority": "Medium",
                "scenario": "Registration with invalid email",
                "description": "Verify system rejects invalid email format",
                "preconditions": "Registration page loaded",
                "test_steps": "1. Enter invalid email format\n2. Fill other required fields\n3. Submit registration",
                "expected_result": "Email validation error\nRegistration not completed",
                "test_data": "Email: invalid-email\nPassword: ValidPass123\nPhone: +1234567890",
                "automation_ready": "Yes",
                "estimated_time": "2 minutes"
            },
            {
                "test_id": "TC-REG-003",
                "test_type": "Functional",
                "category": "Negative",
                "priority": "Medium",
                "scenario": "Registration with existing email",
                "description": "Verify system prevents duplicate registration",
                "preconditions": "User already registered with email",
                "test_steps": "1. Enter existing email address\n2. Complete registration form\n3. Submit registration",
                "expected_result": "Duplicate email error\nRegistration rejected",
                "test_data": "Email: existing@test.com\nPassword: NewPass123\nPhone: +1234567890",
                "automation_ready": "Yes",
                "estimated_time": "2 minutes"
            }
        ],
        "payment": [
            {
                "test_id": "TC-PAY-001",
                "test_type": "Functional",
                "category": "Positive",
                "priority": "Critical",
                "scenario": "Successful credit card payment",
                "description": "Complete payment with valid credit card",
                "preconditions": "Items in cart, payment gateway available",
                "test_steps": "1. Proceed to checkout\n2. Select credit card payment\n3. Enter valid card details\n4. Confirm payment",
                "expected_result": "Payment processed\nOrder confirmation shown\nReceipt emailed",
                "test_data": "Card: 4111-1111-1111-1111\nExp: 12/28\nCVV: 123\nAmount: $99.99",
                "automation_ready": "Yes",
                "estimated_time": "3 minutes"
            }
        ]
    }
    
    return templates.get(requirement_type, [
        {
            "test_id": "TC-GEN-001",
            "test_type": "Functional",
            "category": "Positive",
            "priority": "Medium",
            "scenario": "Basic functionality verification",
            "description": "Test primary functionality",
            "preconditions": "System operational",
            "test_steps": "1. Access the feature\n2. Perform primary action\n3. Verify results",
            "expected_result": "Feature functions as expected\nNo errors in logs",
            "test_data": "Standard test dataset",
            "automation_ready": "To be determined",
            "estimated_time": "2 minutes"
        }
    ])

# ---------- VALIDATION ----------
def validate_test_cases(df):
    """Validate test cases for completeness"""
    validation = {
        "score": 100,
        "issues": [],
        "warnings": [],
        "recommendations": [],
        "summary": {}
    }
    
    if len(df) == 0:
        validation["issues"].append("No test cases generated")
        validation["score"] = 0
        return validation
    
    # Basic validation checks
    if len(df) < 2:
        validation["warnings"].append("Consider adding more test cases for better coverage")
        validation["score"] -= 10
    
    # Check for required fields
    required_fields = ["test_id", "scenario", "test_steps", "expected_result"]
    for field in required_fields:
        if field not in df.columns or df[field].isnull().any():
            validation["warnings"].append(f"Some test cases missing {field}")
            validation["score"] -= 5
    
    # Check category distribution
    if "category" in df.columns:
        categories = df["category"].unique()
        if "Positive" not in categories:
            validation["warnings"].append("Add positive test cases")
            validation["score"] -= 5
        if "Negative" not in categories:
            validation["warnings"].append("Add negative test cases")
            validation["score"] -= 5
    
    # Update session metrics
    st.session_state.metrics["total_cases"] = len(df)
    st.session_state.metrics["validation_score"] = max(0, min(100, validation["score"]))
    
    # Create summary
    validation["summary"] = {
        "total_test_cases": len(df),
        "validation_score": st.session_state.metrics["validation_score"],
        "status": "PASS" if st.session_state.metrics["validation_score"] >= 80 else 
                 "NEEDS IMPROVEMENT" if st.session_state.metrics["validation_score"] >= 60 else 
                 "FAIL"
    }
    
    return validation

# ---------- COLORFUL GRAPHS ----------
def create_category_chart(df):
    """Create colorful bar chart for test categories"""
    if "category" in df.columns and len(df) > 0:
        category_counts = df["category"].value_counts().reset_index()
        category_counts.columns = ['Category', 'Count']
        
        # Create colorful bar chart
        fig = px.bar(
            category_counts,
            x='Category',
            y='Count',
            title='📊 Test Case Distribution by Category',
            color='Category',
            color_discrete_sequence=px.colors.qualitative.Set3,
            text='Count'
        )
        
        fig.update_layout(
            plot_bgcolor='rgba(240,240,240,0.1)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12, family='Arial'),
            height=350,
            margin=dict(l=20, r=20, t=50, b=20),
            showlegend=False,
            xaxis_title="Category",
            yaxis_title="Number of Test Cases"
        )
        
        fig.update_traces(
            texttemplate='%{text}',
            textposition='outside',
            marker_line_color='rgb(8,48,107)',
            marker_line_width=1.5,
            hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>'
        )
        
        return fig
    return None

def create_priority_chart(df):
    """Create colorful horizontal bar chart for priorities"""
    if "priority" in df.columns and len(df) > 0:
        # Define priority order and colors
        priority_order = ['Critical', 'High', 'Medium', 'Low']
        priority_colors = ['#FF6B6B', '#FFD166', '#06D6A0', '#118AB2']
        
        priority_counts = df["priority"].value_counts().reindex(priority_order).fillna(0).reset_index()
        priority_counts.columns = ['Priority', 'Count']
        
        # Create horizontal bar chart
        fig = go.Figure(data=[
            go.Bar(
                y=priority_counts['Priority'],
                x=priority_counts['Count'],
                orientation='h',
                marker=dict(
                    color=priority_colors,
                    line=dict(color='white', width=1)
                ),
                text=priority_counts['Count'],
                textposition='auto',
                hovertemplate='<b>%{y}</b><br>Count: %{x}<extra></extra>'
            )
        ])
        
        fig.update_layout(
            title='🎯 Priority Distribution',
            plot_bgcolor='rgba(240,240,240,0.1)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12, family='Arial'),
            height=300,
            margin=dict(l=20, r=20, t=50, b=20),
            xaxis=dict(showgrid=True, gridcolor='lightgray', title="Number of Test Cases"),
            yaxis=dict(categoryorder='array', categoryarray=priority_order)
        )
        
        return fig
    return None

def create_automation_chart(df):
    """Create colorful pie chart for automation readiness"""
    if "automation_ready" in df.columns and len(df) > 0:
        auto_counts = df["automation_ready"].value_counts()
        
        # Create colorful pie chart
        colors = ['#4ECDC4', '#FF6B6B', '#C7F464']
        
        fig = go.Figure(data=[
            go.Pie(
                labels=auto_counts.index,
                values=auto_counts.values,
                hole=0.4,
                marker=dict(colors=colors, line=dict(color='white', width=2)),
                textinfo='percent+label',
                hoverinfo='label+percent+value',
                textfont=dict(size=12)
            )
        ])
        
        fig.update_layout(
            title='🤖 Automation Readiness',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12, family='Arial'),
            height=350,
            margin=dict(l=20, r=20, t=50, b=20),
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.2,
                xanchor="center",
                x=0.5
            )
        )
        
        return fig
    return None

def create_timeline_chart(df):
    """Create colorful line chart for estimated timeline"""
    if "estimated_time" in df.columns and len(df) > 0:
        # Extract minutes from estimated_time
        times = []
        for t in df["estimated_time"]:
            if isinstance(t, str) and 'minute' in t:
                try:
                    minutes = int(t.split()[0])
                    times.append(minutes)
                except:
                    times.append(0)
            else:
                times.append(0)
        
        if times:
            # Create line chart
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=list(range(1, len(times) + 1)),
                y=times,
                mode='lines+markers',
                name='Estimated Time',
                line=dict(color='#FF9E6D', width=3),
                marker=dict(size=10, color='#FF6B6B'),
                hovertemplate='Test Case %{x}<br>Time: %{y} minutes<extra></extra>'
            ))
            
            fig.update_layout(
                title='⏰ Estimated Test Execution Timeline',
                plot_bgcolor='rgba(240,240,240,0.1)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(size=12, family='Arial'),
                height=300,
                margin=dict(l=20, r=20, t=50, b=20),
                xaxis=dict(
                    title="Test Case Number",
                    showgrid=True,
                    gridcolor='lightgray'
                ),
                yaxis=dict(
                    title="Estimated Time (minutes)",
                    showgrid=True,
                    gridcolor='lightgray'
                )
            )
            
            return fig
    return None

# ---------- EXPORT FUNCTIONALITY ----------
def prepare_export(df, format_type):
    """Prepare test cases for export"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    try:
        if format_type == "Excel":
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                df.to_excel(writer, index=False, sheet_name='TestCases')
                writer.close()
            return output.getvalue(), f"test_cases_{timestamp}.xlsx"
        
        elif format_type == "CSV":
            csv_data = df.to_csv(index=False)
            return csv_data.encode('utf-8'), f"test_cases_{timestamp}.csv"
        
        elif format_type == "JSON":
            json_data = df.to_json(orient='records', indent=2)
            return json_data.encode('utf-8'), f"test_cases_{timestamp}.json"
        
    except Exception as e:
        st.error(f"Error preparing export: {str(e)}")
        return None, None
    
    return None, None

# ---------- MAIN INTERFACE ----------
# Create tabs
tab1, tab2, tab3 = st.tabs(["📋 Test Case Generation", "📊 Analytics Dashboard", "⚙️ Settings"])

with tab1:
    st.header("Test Case Generation")
    
    # Initialize session state
    if 'test_cases' not in st.session_state:
        st.session_state.test_cases = None
    if 'requirement' not in st.session_state:
        st.session_state.requirement = ""
    
    # Requirement Input
    st.subheader("Requirement Specification")
    
    # Preset handling
    preset_map = {
        "Login/Authentication": "As a registered user, I want to securely log in to the system using my credentials to access personalized features and data.",
        "Payment Processing": "As a customer, I want to make secure payments using various payment methods to complete my purchases efficiently.",
        "User Registration": "As a new user, I want to create an account with proper validation to access the platform's services.",
        "Password Reset": "As a user who forgot my password, I want to securely reset it through email verification to regain account access.",
        "Profile Management": "As a user, I want to update and manage my profile information to keep my account details current.",
    }
    
    # Auto-fill based on preset selection
    if preset in preset_map:
        default_text = preset_map[preset]
    else:
        default_text = st.session_state.requirement
    
    requirement_input = st.text_area(
        "Enter requirement or user story:",
        value=default_text,
        height=100,
        placeholder="Example: As a user, I want to authenticate using secure credentials to access the system..."
    )
    
    # Generate button
    generate_col1, generate_col2 = st.columns([1, 3])
    with generate_col1:
        if st.button("Generate Test Cases", type="primary", use_container_width=True):
            if requirement_input.strip():
                st.session_state.requirement = requirement_input
                
                with st.spinner("Generating test cases..."):
                    time.sleep(0.5)
                    
                    # Generate test cases
                    test_cases = generate_test_cases(requirement_input)
                    df = pd.DataFrame(test_cases)
                    st.session_state.test_cases = df
                    
                    # Refresh the page to show results
                    st.rerun()
            else:
                st.warning("Please enter a requirement first.")
    
    # Display results if test cases exist
    if st.session_state.test_cases is not None:
        df = st.session_state.test_cases
        
        # Display success message
        st.success(f"✅ Successfully generated {len(df)} test cases")
        
        # Display metrics
        st.subheader("Test Case Metrics")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Test Cases", len(df))
        with col2:
            high_priority = len(df[df["priority"].isin(["High", "Critical"])])
            st.metric("High Priority", high_priority)
        with col3:
            auto_ready = len(df[df["automation_ready"] == "Yes"])
            st.metric("Automation Ready", auto_ready)
        with col4:
            unique_types = df["test_type"].nunique()
            st.metric("Test Types", unique_types)
        
        # Display test cases table
        st.subheader("Generated Test Cases")
        
        # Create a clean display table
        display_df = df[['test_id', 'scenario', 'category', 'priority', 'automation_ready', 'estimated_time']].copy()
        
        # Display as a table
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )
        
        # Detailed test case view
        st.subheader("Test Case Details")
        
        for idx, row in df.iterrows():
            with st.expander(f"{row['test_id']}: {row['scenario']}"):
                # Two column layout
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Description:**")
                    st.write(row['description'])
                    st.write(f"**Test Type:** {row['test_type']}")
                    st.write(f"**Priority:** {row['priority']}")
                    st.write(f"**Category:** {row['category']}")
                
                with col2:
                    st.write("**Preconditions:**")
                    st.write(row['preconditions'])
                    st.write(f"**Automation:** {row['automation_ready']}")
                    st.write(f"**Estimated Time:** {row.get('estimated_time', 'N/A')}")
                
                # Test Data
                st.write("**Test Data:**")
                st.code(row.get('test_data', 'No test data specified'), language='text')
                
                # Test Steps
                st.write("**Test Steps:**")
                if 'test_steps' in row and row['test_steps']:
                    steps = str(row['test_steps']).split('\n')
                    for step in steps:
                        if step.strip():
                            st.write(f"- {step.strip()}")
                else:
                    st.info("No test steps specified")
                
                # Expected Results
                st.write("**Expected Results:**")
                if 'expected_result' in row and row['expected_result']:
                    results = str(row['expected_result']).split('\n')
                    for result in results:
                        if result.strip():
                            st.success(result.strip())
                else:
                    st.info("No expected results specified")
        
        # Auto-validation
        if auto_validate:
            st.subheader("Quality Validation")
            validation = validate_test_cases(df)
            
            # Display validation score
            score = validation["summary"]["validation_score"]
            status = validation["summary"]["status"]
            
            if status == "PASS":
                st.success(f"✅ **Validation Score:** {score}% - {status}")
            elif status == "NEEDS IMPROVEMENT":
                st.warning(f"⚠️ **Validation Score:** {score}% - {status}")
            else:
                st.error(f"❌ **Validation Score:** {score}% - {status}")
            
            # Display validation details
            if validation["issues"]:
                with st.container():
                    st.error("**Issues:**")
                    for issue in validation["issues"]:
                        st.write(f"- {issue}")
            
            if validation["warnings"]:
                with st.container():
                    st.warning("**Warnings:**")
                    for warning in validation["warnings"]:
                        st.write(f"- {warning}")
            
            if validation["recommendations"]:
                with st.container():
                    st.info("**Recommendations:**")
                    for rec in validation["recommendations"]:
                        st.write(f"- {rec}")
        
        # Export Section - FIXED PLACEMENT
        st.markdown("---")
        st.subheader("Export Test Cases")
        
        # Create a container for export options
        export_container = st.container()
        
        with export_container:
            col1, col2, col3 = st.columns([2, 2, 1])
            
            with col1:
                export_format = st.selectbox(
                    "Select export format:",
                    ["Excel", "CSV", "JSON"],
                    key="export_format_select"
                )
            
            with col2:
                include_metadata = st.checkbox("Include metadata", value=True)
            
            with col3:
                export_button = st.button("📥 Export", use_container_width=True)
            
            # Handle export when button is clicked
            if export_button:
                with st.spinner("Preparing download..."):
                    data, filename = prepare_export(st.session_state.test_cases, export_format)
                    if data:
                        # Create download button
                        st.download_button(
                            label=f"Download {filename}",
                            data=data,
                            file_name=filename,
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" if export_format == "Excel" else 
                                  "text/csv" if export_format == "CSV" else 
                                  "application/json",
                            use_container_width=True,
                            key=f"download_{filename}"
                        )
                        st.success(f"✅ Export ready! Click 'Download {filename}' to save.")
                    else:
                        st.error("Failed to prepare export. Please try again.")

with tab2:
    st.header("📊 Analytics Dashboard")
    
    if st.session_state.test_cases is not None and enable_analytics:
        df = st.session_state.test_cases
        
        # Metrics row
        st.subheader("Overview Metrics")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Test Cases", len(df))
        
        with col2:
            st.metric("Quality Score", f"{st.session_state.metrics['validation_score']}%")
        
        with col3:
            if "estimated_time" in df.columns:
                total_time = 0
                for t in df["estimated_time"]:
                    if isinstance(t, str) and 'minute' in t:
                        try:
                            total_time += int(t.split()[0])
                        except:
                            pass
                st.metric("Total Time", f"{total_time} min")
        
        with col4:
            if "automation_ready" in df.columns:
                auto_percent = (df["automation_ready"] == "Yes").sum() / len(df) * 100
                st.metric("Auto Ready", f"{auto_percent:.1f}%")
        
        # Colorful Charts Section
        st.subheader("Visual Analytics")
        
        # First row of charts
        col1, col2 = st.columns(2)
        
        with col1:
            category_chart = create_category_chart(df)
            if category_chart:
                st.plotly_chart(category_chart, use_container_width=True)
            else:
                st.info("No category data available for chart")
        
        with col2:
            automation_chart = create_automation_chart(df)
            if automation_chart:
                st.plotly_chart(automation_chart, use_container_width=True)
            else:
                st.info("No automation data available for chart")
        
        # Second row of charts
        col3, col4 = st.columns(2)
        
        with col3:
            priority_chart = create_priority_chart(df)
            if priority_chart:
                st.plotly_chart(priority_chart, use_container_width=True)
            else:
                st.info("No priority data available for chart")
        
        with col4:
            timeline_chart = create_timeline_chart(df)
            if timeline_chart:
                st.plotly_chart(timeline_chart, use_container_width=True)
            else:
                st.info("No timeline data available for chart")
        
        # Detailed statistics
        st.subheader("Detailed Statistics")
        stats_data = {
            "Metric": ["Total Test Cases", "High Priority", "Critical Priority", 
                      "Automation Ready", "Positive Tests", "Negative Tests",
                      "Functional Tests", "Total Estimated Time"],
            "Value": [
                len(df),
                (df["priority"] == "High").sum() if "priority" in df.columns else 0,
                (df["priority"] == "Critical").sum() if "priority" in df.columns else 0,
                (df["automation_ready"] == "Yes").sum() if "automation_ready" in df.columns else 0,
                (df["category"] == "Positive").sum() if "category" in df.columns else 0,
                (df["category"] == "Negative").sum() if "category" in df.columns else 0,
                (df["test_type"] == "Functional").sum() if "test_type" in df.columns else 0,
                f"{total_time} minutes" if 'total_time' in locals() else "N/A"
            ]
        }
        
        stats_df = pd.DataFrame(stats_data)
        st.dataframe(
            stats_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Metric": st.column_config.TextColumn("Metric", width="medium"),
                "Value": st.column_config.TextColumn("Value", width="small")
            }
        )
        
    else:
        st.info("👈 Generate test cases first to view analytics dashboard.")

with tab3:
    st.header("⚙️ Platform Settings")
    
    # Application Settings
    st.subheader("Application Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        default_export = st.selectbox(
            "Default Export Format",
            ["Excel", "CSV", "JSON"],
            index=0
        )
        
        auto_save = st.selectbox(
            "Auto-save Interval",
            ["Disabled", "5 minutes", "15 minutes", "30 minutes", "1 hour"],
            index=2
        )
    
    with col2:
        enable_backup = st.checkbox("Enable automatic backups", value=True)
        show_tips = st.checkbox("Show help tips", value=True)
        dark_mode = st.checkbox("Enable dark mode", value=False)
    
    # Chart Settings
    st.subheader("Chart Settings")
    
    col3, col4 = st.columns(2)
    
    with col3:
        chart_theme = st.selectbox(
            "Chart Color Theme",
            ["Vibrant", "Pastel", "Professional", "Colorblind Friendly"],
            index=0
        )
        
        chart_animations = st.checkbox("Enable chart animations", value=True)
    
    with col4:
        show_chart_labels = st.checkbox("Show chart labels", value=True)
        export_charts = st.checkbox("Allow chart export", value=True)
    
    # Save button
    if st.button("💾 Save Settings", type="primary", use_container_width=True):
        st.success("✅ Settings saved successfully!")
        time.sleep(1)

# ---------- FOOTER ----------
st.markdown("---")
st.caption(f"TestFlow AI | Enterprise Test Case Management Platform | Version 2.1 | {datetime.now().strftime('%Y-%m-%d %H:%M')}")

# ---------- INITIALIZE SESSION STATE ----------
if 'test_cases' not in st.session_state:
    st.session_state.test_cases = None
if 'metrics' not in st.session_state:
    st.session_state.metrics = {"total_cases": 0, "validation_score": 0}
if 'requirement' not in st.session_state:
    st.session_state.requirement = ""
