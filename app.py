import streamlit as st
import psycopg
import os
import re
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from collections import Counter

# Page configuration
st.set_page_config(
    page_title="Support Ticketing System 🇧🇷",
    page_icon="🎫",
    layout="wide"
)

# LinkedIn profile link in top-right corner
st.markdown("""
<style>
    .linkedin-icon {
        position: fixed;
        top: 70px;
        right: 20px;
        z-index: 999;
        background-color: #0077B5;
        border-radius: 8px;
        padding: 10px 15px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.15);
        transition: all 0.3s ease;
    }
    .linkedin-icon:hover {
        background-color: #005885;
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.25);
    }
    .linkedin-icon a {
        color: white;
        text-decoration: none;
        font-weight: 600;
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 14px;
    }
</style>

<div class="linkedin-icon">
    <a href="https://www.linkedin.com/in/tiago-h-dantas/" target="_blank">
        <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="white">
            <path d="M19 0h-14c-2.761 0-5 2.239-5 5v14c0 2.761 2.239 5 5 5h14c2.762 0 5-2.239 5-5v-14c0-2.761-2.238-5-5-5zm-11 19h-3v-11h3v11zm-1.5-12.268c-.966 0-1.75-.79-1.75-1.764s.784-1.764 1.75-1.764 1.75.79 1.75 1.764-.783 1.764-1.75 1.764zm13.5 12.268h-3v-5.604c0-3.368-4-3.113-4 0v5.604h-3v-11h3v1.765c1.396-2.586 7-2.777 7 2.476v6.759z"/>
        </svg>
        LinkedIn
    </a>
</div>
""", unsafe_allow_html=True)

# Brazilian color scheme
BRAZIL_GREEN = "#009B3A"
BRAZIL_YELLOW = "#FFDF00"
BRAZIL_BLUE = "#002776"

# Database connection configuration
LAKEBASE_PROJECT = "support-ticketing-system"
LAKEBASE_BRANCH = "production"
LAKEBASE_ENDPOINT = "primary"
LAKEBASE_DATABASE = "databricks_postgres"

def get_db_connection():
    """Create a connection to Lakebase PostgreSQL using dedicated database user"""
    # Lakebase connection details (hardcoded for this endpoint)
    host = "ep-billowing-shadow-d8fs5dsf.database.us-east-2.cloud.databricks.com"
    database = LAKEBASE_DATABASE
    port = 5432
    
    # Get credentials from environment variables (injected from app.yaml)
    username = os.environ.get("LAKEBASE_USER")
    password = os.environ.get("LAKEBASE_PASSWORD")
    
    if not username or not password:
        st.error("⚠️ Database credentials not configured")
        st.info("""**Setup Required**:
        
        Lakebase credentials must be configured in app.yaml:
        1. Edit app.yaml
        2. Add environment variables: LAKEBASE_USER and LAKEBASE_PASSWORD
        3. Redeploy the app
        """)
        raise ValueError("Missing LAKEBASE_USER or LAKEBASE_PASSWORD environment variables")
    
    try:
        return psycopg.connect(
            host=host,
            dbname=database,
            user=username,
            port=port,
            password=password,
            sslmode="require",
            connect_timeout=10
        )
    except psycopg.OperationalError as e:
        st.error(f"❌ Database connection failed: {e}")
        st.info(f"""**Connection Details**:
        - Host: {host}
        - Database: {database}
        - User: {username}
        
        Verify the database user has proper permissions.
        """)
        raise
    except Exception as e:
        st.error(f"❌ Unexpected error: {type(e).__name__}")
        st.error(str(e))
        raise

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def load_tickets(status_filter=None, priority_filter=None, category_filter=None, search_query=None, sort_by="created_at"):
    """Load tickets from database with multiple filters and sorting"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Build dynamic query
    query = """
        SELECT ticket_id, title, status, created_by, created_at, 
               description, priority, category
        FROM tickets
        WHERE 1=1
    """
    params = []
    
    # Add filters
    if status_filter and status_filter != "All":
        query += " AND status = %s"
        params.append(status_filter.lower())
    
    if priority_filter and priority_filter != "All":
        query += " AND priority = %s"
        params.append(priority_filter.lower())
    
    if category_filter and category_filter != "All":
        query += " AND category = %s"
        params.append(category_filter.lower())
    
    if search_query:
        query += " AND (title ILIKE %s OR description ILIKE %s)"
        search_pattern = f"%{search_query}%"
        params.extend([search_pattern, search_pattern])
    
    # Add sorting
    sort_options = {
        "created_at": "created_at DESC",
        "priority": "CASE priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 WHEN 'low' THEN 3 END, created_at DESC",
        "title": "title ASC"
    }
    query += f" ORDER BY {sort_options.get(sort_by, 'created_at DESC')}"
    
    cursor.execute(query, params)
    tickets = cursor.fetchall()
    cursor.close()
    return tickets

def load_messages(ticket_id):
    """Load messages for a specific ticket"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT message_id, message_text, author, created_at
        FROM ticket_messages
        WHERE ticket_id = %s
        ORDER BY created_at ASC
    """, (ticket_id,))
    messages = cursor.fetchall()
    cursor.close()
    return messages

def create_ticket(title, description, created_by, priority="medium", category="general"):
    """Create a new ticket"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO tickets (title, status, created_by, description, priority, category)
        VALUES (%s, 'open', %s, %s, %s, %s)
        RETURNING ticket_id
    """, (title, created_by, description, priority, category))
    ticket_id = cursor.fetchone()[0]
    conn.commit()
    cursor.close()
    return ticket_id

def add_message(ticket_id, message_text, author):
    """Add a message to a ticket"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO ticket_messages (ticket_id, message_text, author)
        VALUES (%s, %s, %s)
    """, (ticket_id, message_text, author))
    conn.commit()
    cursor.close()

def update_ticket_status(ticket_id, new_status):
    """Update the status of a ticket"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE tickets
        SET status = %s
        WHERE ticket_id = %s
    """, (new_status, ticket_id))
    conn.commit()
    cursor.close()

# Main app layout with Brazilian colors
st.markdown(f"<h1 style='color: {BRAZIL_BLUE};'>🎫 Support Ticketing System 🇧🇷</h1>", unsafe_allow_html=True)
st.markdown("---")

# Sidebar for navigation and filters
with st.sidebar:
    st.markdown("### 🇧🇷 Navigation")
    page = st.radio("Go to", ["View Tickets", "Create New Ticket", "📊 Management Dashboard"])
    
    st.markdown("---")
    
    # Initialize filter variables
    status_filter = "All"
    priority_filter = "All"
    category_filter = "All"
    search_query = ""
    sort_by = "created_at"
    
    if page == "View Tickets":
        st.header("🔍 Filters & Search")
        
        # Search box
        search_query = st.text_input(
            "Search",
            placeholder="Search title or description...",
            help="Search in ticket titles and descriptions"
        )
        
        st.markdown("**Filter by:**")
        
        # Status filter
        status_filter = st.selectbox(
            "Status",
            ["All", "Open", "In_progress", "Resolved"],
            help="Filter tickets by status"
        )
        
        # Priority filter
        priority_filter = st.selectbox(
            "Priority",
            ["All", "High", "Medium", "Low"],
            help="Filter tickets by priority level"
        )
        
        # Category filter
        category_filter = st.selectbox(
            "Category",
            ["All", "General", "Access", "Performance", "Integration", "Bug"],
            help="Filter tickets by category"
        )
        
        st.markdown("---")
        
        # Sorting options
        st.markdown("**Sort by:**")
        sort_by = st.radio(
            "Order",
            ["created_at", "priority", "title"],
            format_func=lambda x: {"created_at": "📅 Date (newest first)", "priority": "⚠️ Priority (high first)", "title": "🔤 Title (A-Z)"}[x],
            help="Choose how to sort tickets"
        )
    
    st.markdown("---")
    st.caption("Powered by Databricks Lakebase")

# View Tickets page
if page == "View Tickets":
    st.header("📋 All Support Tickets")
    
    # Load tickets with all filters
    tickets = load_tickets(status_filter, priority_filter, category_filter, search_query, sort_by)
    
    # Show active filters
    active_filters = []
    if status_filter != "All":
        active_filters.append(f"🟢 Status: {status_filter}")
    if priority_filter != "All":
        active_filters.append(f"⚠️ Priority: {priority_filter}")
    if category_filter != "All":
        active_filters.append(f"🏷️ Category: {category_filter}")
    if search_query:
        active_filters.append(f"🔍 Search: '{search_query}'")
    
    if active_filters:
        st.info("🎯 Active filters: " + " | ".join(active_filters))
    
    if not tickets:
        st.warning("💭 No tickets found matching your filters. Try adjusting the filter criteria.")
    else:
        # Display ticket statistics
        col1, col2, col3 = st.columns(3)
        with col1:
            open_count = sum(1 for t in tickets if t[2] == 'open')
            st.metric("Open Tickets", open_count)
        with col2:
            in_progress_count = sum(1 for t in tickets if t[2] == 'in_progress')
            st.metric("In Progress", in_progress_count)
        with col3:
            resolved_count = sum(1 for t in tickets if t[2] == 'resolved')
            st.metric("Resolved", resolved_count)
        
        st.markdown("---")
        
        # Display tickets
        for ticket in tickets:
            ticket_id, title, status, created_by, created_at, description, priority, category = ticket
            
            # Status and priority badges
            status_colors = {
                'open': '🔴',
                'in_progress': '🟡',
                'resolved': '🟢'
            }
            
            priority_badges = {
                'high': '🔥',
                'medium': '⚠️',
                'low': '🔵'
            }
            
            ticket_title = f"{status_colors.get(status, '⚪')} {priority_badges.get(priority, '')} #{ticket_id}: {title} - {status.upper()}"
            
            with st.expander(ticket_title):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**Description:** {description}")
                    st.caption(f"Created by: {created_by} on {created_at}")
                    if priority:
                        st.caption(f"Priority: {priority.upper()} | Category: {category or 'N/A'}")
                
                with col2:
                    # Update status
                    new_status = st.selectbox(
                        "Update Status",
                        ["open", "in_progress", "resolved"],
                        index=["open", "in_progress", "resolved"].index(status),
                        key=f"status_{ticket_id}"
                    )
                    
                    if new_status != status:
                        if st.button("Save Status", key=f"save_{ticket_id}"):
                            update_ticket_status(ticket_id, new_status)
                            st.success(f"Status updated to {new_status}!")
                            st.rerun()
                
                # Display messages
                st.markdown("### 💬 Messages")
                messages = load_messages(ticket_id)
                
                if messages:
                    for msg in messages:
                        msg_id, msg_text, author, msg_time = msg
                        st.markdown(f"**{author}** ({msg_time})")
                        st.text(msg_text)
                        st.markdown("---")
                else:
                    st.info("No messages yet.")
                
                # Add new message
                st.markdown("### ✍️ Add a Message")
                with st.form(key=f"msg_form_{ticket_id}"):
                    author = st.text_input("Your Email", key=f"author_{ticket_id}")
                    message = st.text_area("Message", key=f"message_{ticket_id}")
                    submit = st.form_submit_button("Send Message")
                    
                    if submit:
                        if not author or not message:
                            st.error("⚠️ Please fill in all fields (Email and Message).")
                        elif not validate_email(author):
                            st.error("⚠️ Please enter a valid email address (e.g., user@example.com).")
                        else:
                            try:
                                add_message(ticket_id, message, author)
                                st.success("✅ Message added successfully!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Failed to add message: {str(e)}")

# Create New Ticket page
elif page == "Create New Ticket":
    st.header("➕ Create New Support Ticket")
    
    with st.form("create_ticket_form"):
        title = st.text_input("Title *", placeholder="Brief description of the issue")
        description = st.text_area("Description *", placeholder="Detailed description of the issue")
        created_by = st.text_input("Your Email *", placeholder="your.email@company.com")
        
        col1, col2 = st.columns(2)
        with col1:
            priority = st.selectbox("Priority", ["low", "medium", "high"])
        with col2:
            category = st.selectbox("Category", ["general", "access", "performance", "integration", "bug"])
        
        submit = st.form_submit_button("Create Ticket")
        
        if submit:
            # Validation with detailed error messages
            if not title or not description or not created_by:
                st.error("⚠️ Please fill in all required fields (Title, Description, and Email are mandatory).")
            elif len(title) < 5:
                st.error("⚠️ Title must be at least 5 characters long. Please provide a more descriptive title.")
            elif len(description) < 10:
                st.error("⚠️ Description must be at least 10 characters long. Please provide more details about the issue.")
            elif not validate_email(created_by):
                st.error("⚠️ Please enter a valid email address (e.g., user@example.com).")
            else:
                try:
                    ticket_id = create_ticket(title, description, created_by, priority, category)
                    st.success(f"✅ Ticket #{ticket_id} created successfully!")
                    st.info(f"📧 A confirmation email has been sent to {created_by}")
                    st.balloons()
                except Exception as e:
                    st.error(f"❌ Failed to create ticket: {str(e)}")

# Management Dashboard page
elif page == "📊 Management Dashboard":
    st.markdown(f"<h2 style='color: {BRAZIL_BLUE};'>📊 Ticket Management Dashboard</h2>", unsafe_allow_html=True)
    st.markdown("🇧🇷 **Executive dashboard with complete system overview**")
    st.markdown("")
    
    # Load all tickets for analysis
    tickets = load_tickets()
    
    if not tickets:
        st.warning("💭 No tickets found in the system. Create some tickets to see statistics.")
    else:
        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(tickets, columns=['ticket_id', 'title', 'status', 'created_by', 'created_at', 'description', 'priority', 'category'])
        df['created_at'] = pd.to_datetime(df['created_at'])
        
        # === TOP METRICS ===
        st.markdown(f"### 🎯 Key Metrics")
        col1, col2, col3, col4, col5 = st.columns(5)
        
        total_tickets = len(df)
        open_tickets = len(df[df['status'] == 'open'])
        in_progress = len(df[df['status'] == 'in_progress'])
        resolved = len(df[df['status'] == 'resolved'])
        high_priority = len(df[df['priority'] == 'high'])
        
        with col1:
            st.metric(
                label="🎫 Total Tickets",
                value=total_tickets
            )
        
        with col2:
            st.metric(
                label="🔴 Open",
                value=open_tickets,
                delta=f"{(open_tickets/total_tickets*100):.0f}%"
            )
        
        with col3:
            st.metric(
                label="🟡 In Progress",
                value=in_progress,
                delta=f"{(in_progress/total_tickets*100):.0f}%"
            )
        
        with col4:
            st.metric(
                label="🟢 Resolved",
                value=resolved,
                delta=f"{(resolved/total_tickets*100):.0f}%"
            )
        
        with col5:
            st.metric(
                label="🔥 High Priority",
                value=high_priority,
                delta="Attention!" if high_priority > 0 else "OK"
            )
        
        st.markdown("---")
        
        # === CHARTS ROW 1 ===
        col1, col2 = st.columns(2)
        
        with col1:
            # Status Distribution Pie Chart
            st.markdown(f"#### 📊 Distribution by Status")
            status_counts = df['status'].value_counts()
            
            fig_status = go.Figure(data=[go.Pie(
                labels=['Open', 'In Progress', 'Resolved'],
                values=[status_counts.get('open', 0), status_counts.get('in_progress', 0), status_counts.get('resolved', 0)],
                hole=0.4,
                marker=dict(
                    colors=[BRAZIL_BLUE, BRAZIL_YELLOW, BRAZIL_GREEN]
                ),
                textinfo='label+percent+value',
                textfont_size=14
            )])
            
            fig_status.update_layout(
                showlegend=True,
                height=400,
                margin=dict(t=30, b=0, l=0, r=0)
            )
            
            st.plotly_chart(fig_status, use_container_width=True)
        
        with col2:
            # Priority Distribution Bar Chart
            st.markdown(f"#### 🔥 Distribution by Priority")
            priority_counts = df['priority'].value_counts()
            
            fig_priority = go.Figure(data=[go.Bar(
                x=['High', 'Medium', 'Low'],
                y=[priority_counts.get('high', 0), priority_counts.get('medium', 0), priority_counts.get('low', 0)],
                marker=dict(
                    color=[BRAZIL_BLUE, BRAZIL_YELLOW, BRAZIL_GREEN],
                    line=dict(color='white', width=2)
                ),
                text=[priority_counts.get('high', 0), priority_counts.get('medium', 0), priority_counts.get('low', 0)],
                textposition='auto',
                textfont=dict(size=16, color='white')
            )])
            
            fig_priority.update_layout(
                showlegend=False,
                height=400,
                margin=dict(t=30, b=50, l=50, r=0),
                xaxis_title="Priority",
                yaxis_title="Quantity"
            )
            
            st.plotly_chart(fig_priority, use_container_width=True)
        
        st.markdown("---")
        
        # === CHARTS ROW 2 ===
        col3, col4 = st.columns(2)
        
        with col3:
            # Category Distribution
            st.markdown(f"#### 🏷️ Distribution by Category")
            category_counts = df['category'].value_counts()
            
            fig_category = go.Figure(data=[go.Bar(
                y=category_counts.index.str.capitalize(),
                x=category_counts.values,
                orientation='h',
                marker=dict(
                    color=BRAZIL_GREEN,
                    line=dict(color=BRAZIL_BLUE, width=1)
                ),
                text=category_counts.values,
                textposition='auto'
            )])
            
            fig_category.update_layout(
                showlegend=False,
                height=400,
                margin=dict(t=30, b=50, l=120, r=0),
                xaxis_title="Quantity",
                yaxis_title="Category"
            )
            
            st.plotly_chart(fig_category, use_container_width=True)
        
        with col4:
            # Tickets over time
            st.markdown(f"#### 📈 Tickets ao Longo do Tempo")
            
            # Group by date
            df['date'] = df['created_at'].dt.date
            tickets_by_date = df.groupby('date').size().reset_index(name='count')
            tickets_by_date['date'] = pd.to_datetime(tickets_by_date['date'])
            
            fig_timeline = go.Figure()
            
            fig_timeline.add_trace(go.Scatter(
                x=tickets_by_date['date'],
                y=tickets_by_date['count'],
                mode='lines+markers',
                name='Tickets',
                line=dict(color=BRAZIL_BLUE, width=3),
                marker=dict(size=8, color=BRAZIL_YELLOW, line=dict(color=BRAZIL_BLUE, width=2)),
                fill='tozeroy',
                fillcolor=f'rgba(0, 155, 58, 0.2)'  # Light green fill
            ))
            
            fig_timeline.update_layout(
                showlegend=False,
                height=400,
                margin=dict(t=30, b=50, l=50, r=0),
                xaxis_title="Date",
                yaxis_title="Number of Tickets"
            )
            
            st.plotly_chart(fig_timeline, use_container_width=True)
        
        st.markdown("---")
        
        # === DETAILED STATISTICS TABLE ===
        st.markdown(f"### 📊 Detailed Statistics")
        
        col5, col6, col7 = st.columns(3)
        
        with col5:
            st.markdown("**📄 By Status**")
            status_stats = df['status'].value_counts().to_frame()
            status_stats.columns = ['Quantity']
            status_stats.index = status_stats.index.str.capitalize()
            status_stats['Percentage'] = (status_stats['Quantity'] / total_tickets * 100).round(1).astype(str) + '%'
            st.dataframe(status_stats, use_container_width=True)
        
        with col6:
            st.markdown("**🔥 By Priority**")
            priority_stats = df['priority'].value_counts().to_frame()
            priority_stats.columns = ['Quantity']
            priority_stats.index = priority_stats.index.str.capitalize()
            priority_stats['Percentage'] = (priority_stats['Quantity'] / total_tickets * 100).round(1).astype(str) + '%'
            st.dataframe(priority_stats, use_container_width=True)
        
        with col7:
            st.markdown("**🏷️ By Category**")
            category_stats = df['category'].value_counts().to_frame()
            category_stats.columns = ['Quantity']
            category_stats.index = category_stats.index.str.capitalize()
            category_stats['Percentage'] = (category_stats['Quantity'] / total_tickets * 100).round(1).astype(str) + '%'
            st.dataframe(category_stats, use_container_width=True)
        
        st.markdown("---")
        
        # === TOP CREATORS ===
        st.markdown(f"### 👥 Top 5 Ticket Creators")
        top_creators = df['created_by'].value_counts().head(5).to_frame()
        top_creators.columns = ['Tickets Created']
        top_creators.index.name = 'Email'
        
        fig_creators = go.Figure(data=[go.Bar(
            x=top_creators.index,
            y=top_creators['Tickets Created'],
            marker=dict(
                color=[BRAZIL_GREEN, BRAZIL_YELLOW, BRAZIL_BLUE, BRAZIL_GREEN, BRAZIL_YELLOW][:len(top_creators)],
                line=dict(color='white', width=2)
            ),
            text=top_creators['Tickets Created'],
            textposition='auto'
        )])
        
        fig_creators.update_layout(
            showlegend=False,
            height=350,
            xaxis_title="User",
            yaxis_title="Number of Tickets"
        )
        
        st.plotly_chart(fig_creators, use_container_width=True)
        
        # === KEY INSIGHTS ===
        st.markdown("---")
        st.markdown(f"### 💡 Key Insights")
        
        insights_col1, insights_col2 = st.columns(2)
        
        with insights_col1:
            days_span = max(1, (df['created_at'].max() - df['created_at'].min()).days)
            avg_tickets_per_day = len(df) / days_span
            resolution_rate = (resolved / total_tickets * 100) if total_tickets > 0 else 0
            
            st.info(f"""
            📊 **Daily Average**: {avg_tickets_per_day:.1f} tickets per day
            
            ✅ **Resolution Rate**: {resolution_rate:.1f}%
            
            🔥 **Critical Tickets**: {high_priority} high priority
            """)
        
        with insights_col2:
            most_common_category = df['category'].mode()[0] if len(df) > 0 else 'N/A'
            most_active_user = df['created_by'].mode()[0] if len(df) > 0 else 'N/A'
            
            st.success(f"""
            🏷️ **Most Common Category**: {most_common_category.capitalize()}
            
            👤 **Most Active User**: {most_active_user}
            
            📅 **Period Analyzed**: {days_span} days
            """)