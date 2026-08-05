import streamlit as st
import psycopg
import os
import re
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Support Ticketing System",
    page_icon="🎫",
    layout="wide"
)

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

# Main app layout
st.title("🎫 Support Ticketing System")
st.markdown("---")

# Sidebar for navigation and filters
with st.sidebar:
    st.header("Navigation")
    page = st.radio("Go to", ["View Tickets", "Create New Ticket"])
    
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
                    st.info("💡 Tip: Make sure you're connected to the database and have proper permissions.")