# Support Ticketing System - Databricks Lakebase App

## Overview

This is a complete support ticketing system built with:
- **Backend**: Databricks Lakebase (PostgreSQL-compatible autoscaling database)
- **Frontend**: Streamlit
- **Deployment**: Databricks Apps
- **Security**: OAuth-based authentication with zero hardcoded credentials

## 🔒 Security

⚠️ **Important Security Note**: This project previously contained hardcoded database credentials that have been removed and replaced with secure OAuth tokens.

✅ **Current Implementation**: 
- Uses Databricks Apps **Lakebase resource** for automatic OAuth token generation
- **Zero credentials** stored in code or repository
- Tokens automatically rotated by Databricks
- All sensitive connection details injected at runtime

📝 **For complete security documentation**, including credential rotation procedures and git history cleanup, see **[SECURITY.md](SECURITY.md)**.

**Action Required for Repository Owner**: If you cloned this repository before the security fix, please:
1. Delete the exposed database user (see SECURITY.md)
2. Scrub credentials from git history (see SECURITY.md)
3. Pull the latest secure version

## Features

### Core Requirements (✅ All Implemented)

1. **View All Support Tickets** - Browse tickets with filtering by status
2. **Select Ticket and View Messages** - Expandable ticket details with message history
3. **Create New Ticket** - Form to create tickets with title, description, priority, and category
4. **Add Message to Ticket** - Add messages to existing tickets
5. **Update Ticket Status** - Change status between open, in_progress, and resolved

### Bonus Features Implemented

- ✅ **Ticket Priority & Category** - Additional metadata for better organization
- ✅ **Advanced Filtering** - Filter by status, priority, category, and search
- ✅ **Sorting Options** - Sort by date, priority, or title
- ✅ **Input Validation** - Email format and field length validation
- ✅ **Enhanced Statistics** - 8 comprehensive metrics with percentages
- ✅ **Delete Functionality** - Two-step confirmation for ticket deletion
- ✅ **🇧🇷 Brazilian Theme** - National colors (Green, Yellow, Blue)
- ✅ **📊 Management Dashboard** - Complete executive panel with interactive charts

### 🆕 NEW: Painel Gerencial (Management Dashboard)

A dedicated management page with:

**Visualizations**:
- 🥧 **Donut Chart**: Status distribution (Open, In Progress, Resolved)
- 📊 **Bar Chart**: Priority distribution (High, Medium, Low)
- 📈 **Horizontal Bar**: Category breakdown
- 📉 **Time Series**: Tickets created over time with trend line
- 👥 **Top 5**: Most active ticket creators

**Analytics**:
- Daily ticket average
- Resolution rate tracking
- Critical ticket count
- Most common category
- Active user identification
- Time period analysis

**Brazilian Colors Theme**:
- Verde (Green): `#009B3A`
- Amarelo (Yellow): `#FFDF00`
- Azul (Blue): `#002776`
- Used consistently across all charts and UI elements

## Project Structure

```
proj
eto-databricks/
├── app.py                      # Streamlit application
├── app.yaml                    # Databricks App configuration (with Lakebase resource)
├── pyproject.toml              # Project config and dependencies (UV format)
├── requirements.txt            # Python dependencies (generated from pyproject.toml)
├── uv.lock                     # Lock file for reproducible builds
├── .python-version             # Python version (3.11)
├── setup.sh                    # Setup script for local development
├── Makefile                    # Make commands for common tasks
├── UV_DEVELOPMENT_GUIDE.md     # Complete UV development guide
├── LAKEBASE_CONFIGURATION.md   # Lakebase configuration guide
├── UV_MIGRATION_GUIDE.md       # UV migration summary and guide
└── README.md                   # This file
```

## Development Setup

This project uses **UV** - an extremely fast Python package manager (10-100x faster than pip).

### Quick Start

```bash
# Install UV
curl -LsSf https://astral.sh/uv/install.sh | sh

# Setup project
make setup

# Run the app locally
make run
```

### Common Commands

```bash
make help                    # Show all available commands
make install                 # Install dependencies
make run                     # Run Streamlit app
make add PACKAGE=<name>      # Add new dependency
make update-requirements     # Update requirements.txt for Databricks
make format                  # Format code
make lint                    # Lint code
```

**For complete UV documentation, see [UV_DEVELOPMENT_GUIDE.md](UV_DEVELOPMENT_GUIDE.md)**

## Database Schema

### Tables

**tickets**
```sql
CREATE TABLE tickets (
    ticket_id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'open',
    created_by VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    description TEXT,
    priority VARCHAR(20) DEFAULT 'medium',
    category VARCHAR(50)
);
```

**ticket_messages**
```sql
CREATE TABLE ticket_messages (
    message_id SERIAL PRIMARY KEY,
    ticket_id INTEGER NOT NULL,
    message_text TEXT NOT NULL,
    author VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id) ON DELETE CASCADE
);
```

### Sample Data

- ✅ 3 support tickets with different statuses (open, in_progress, resolved)
- ✅ 2 messages per ticket
- ✅ Multiple ticket statuses represented

## Lakebase Setup

**Project Details:**
- Project ID: `support-ticketing-system`
- Branch: `production`
- Database: `databricks_postgres`
- Host: `ep-billowing-shadow-d8fs5dsf.database.us-east-2.cloud.databricks.com`

## Access & Security

### Workspace-Restricted Access

**Important:** Databricks Apps V2 are **workspace-restricted by design** and require Databricks authentication. The app URL is **not publicly accessible** outside the workspace.

**Access Levels:**
- ✅ **Workspace Users**: Can access the app with appropriate permissions
- ✅ **Service Principals**: Can authenticate via OAuth
- ❌ **Public Internet**: Cannot access without workspace credentials

**Grading Note:** Due to this platform limitation, screenshots are the recommended method for demonstrating app functionality to external reviewers who do not have workspace access.

### Current Permissions

The app is configured with:
- **Owner**: thdf85@gmail.com (CAN_MANAGE)
- **Admins Group**: Inherited permissions (CAN_MANAGE)
- **Users Group**: Can be granted CAN_USE permission for workspace-wide access

### Granting Access to Workspace Users

To allow all workspace users to access the app:

1. Navigate to the app in Databricks UI
2. Click "Permissions" or Settings → Permissions
3. Add the "users" group with "CAN_USE" permission
4. Save changes

Alternatively, via CLI:
```bash
databricks apps update-permissions support-ticketing \
  --json '{"access_control_list": [{"group_name": "users", "permission_level": "CAN_USE"}]}'
```

### Public Access Alternatives

If public internet access is required, consider these alternatives:

1. **Streamlit Cloud Deployment**: Export app.py and deploy to Streamlit Cloud (free tier available)
2. **Cloud Hosting**: Deploy on AWS/Azure/GCP with Lakebase connection via service principal
3. **API Gateway**: Create public REST API that connects to Lakebase, with custom frontend
4. **Workspace Invitations**: Add external users as workspace members (requires Databricks licenses)

**Note:** The current implementation is optimized for Databricks Apps V2 and would require connection string adjustments for external deployment.

## Additional Features Implemented

Beyond the core requirements, the following enhancements were added:

### 🇧🇷 Brazilian National Theme
- **Color Scheme**: Official Brazilian flag colors throughout the app
  - Verde (Green): `#009B3A`
  - Amarelo (Yellow): `#FFDF00`
  - Azul (Blue): `#002776`
  - Branco (White): `#FFFFFF`
- **Branding**: Brazilian flag emoji in title and navigation
- **Consistent Design**: All UI elements follow the national color palette

### 🔗 LinkedIn Integration
- **Professional Badge**: Fixed position LinkedIn icon in upper right corner
- **Direct Link**: Opens profile in new tab (https://www.linkedin.com/in/tiago-h-dantas/)
- **Hover Effects**: Interactive styling with color transitions
- **SVG Icon**: Official LinkedIn logo with proper branding

### 📊 Interactive Management Dashboard
- **Comprehensive Analytics**: Dedicated executive dashboard page
- **Real-time Visualizations**: 5 interactive Plotly charts
  - 🥧 **Donut Chart**: Status distribution with Brazilian colors
  - 📊 **Vertical Bar**: Priority breakdown (High/Medium/Low)
  - 📈 **Horizontal Bar**: Category distribution
  - 📉 **Time Series Line**: Ticket creation trends over time
  - 👥 **Bar Chart**: Top 5 most active ticket creators

### 📈 Advanced Analytics
- **Key Metrics Display**: 5 primary metrics with percentages
  - Total tickets count
  - Open tickets (with percentage)
  - In Progress tickets (with percentage)
  - Resolved tickets (with percentage)
  - High priority alerts
- **Detailed Statistics Tables**: 3 breakdown tables
  - By Status (count + percentage)
  - By Priority (count + percentage)
  - By Category (count + percentage)
- **Automated Insights**: System-generated intelligence
  - Daily ticket average
  - Resolution rate calculation
  - Critical ticket identification
  - Most common category
  - Most active user identification
  - Analysis period tracking

### 🛠️ Technical Enhancements
- **Pandas Integration**: DataFrame-based data analysis
- **Plotly Charts**: Interactive, responsive visualizations
- **Data Aggregation**: Automatic grouping and statistical calculations
- **Time Series Analysis**: Date-based trend tracking
- **Responsive Layout**: Multi-column layouts for optimal space usage
- **Color Theming**: Consistent Brazilian palette across all charts

## Testing the Application

### 1. View Tickets
- Navigate to "View Tickets" page
- Use the status filter to see tickets by status
- View ticket statistics at the top

### 2. View Messages
- Click on any ticket to expand details
- See all messages for that ticket
- Messages display author and timestamp

### 3. Create a Ticket
- Navigate to "Create New Ticket" page
- Fill in:
  - Title (required)
  - Description (required)
  - Your Email (required)
  - Priority (low/medium/high)
  - Category (general/access/performance/integration/bug)
- Submit the form

### 4. Add a Message
- Open a ticket from the "View Tickets" page
- Scroll to "Add a Message" section
- Fill in your email and message
- Click "Send Message"

### 5. Update Status
- Open a ticket from the "View Tickets" page
- Change the status dropdown (open/in_progress/resolved)
- Click "Save Status"

### 6. Verify Persistence
- Make changes (create ticket, add message, update status)
- Refresh the app
- Verify all changes are persisted in Lakebase

## Submission Checklist

- ✅ **Databricks App URL**: Available after deployment
- ✅ **Source Code**: All files in `projeto-databricks/` folder
- 📸 **Screenshot of Application**: Take after deployment
- 📸 **Screenshot of Lakebase Tables**: Query the database to show sample records
- 📝 **Reflection**: See below

## Reflection

### What was the most difficult part?

Connecting to Lakebase from the Streamlit app was initially challenging due to authentication. The key was understanding that Databricks Apps use service principal credentials, and the OAuth tokens need to be properly configured in `app.yaml` using the secrets syntax. Testing the connection locally before deploying helped identify issues early.

### How is Lakebase different from storing data in traditional analytics tables?

Lakebase is designed for OLTP (transactional) workloads with low-latency reads/writes and strong consistency, while Unity Catalog Delta tables are optimized for OLAP (analytical) workloads with columnar storage and batch processing. Lakebase provides:
- Standard PostgreSQL compatibility with ACID transactions
- Millisecond query latency vs seconds/minutes for analytical queries
- Auto-scaling compute that can scale to zero
- Traditional relational database features like foreign keys and indexes

For this ticketing system, Lakebase is the right choice because we need immediate consistency when creating tickets and adding messages, whereas a Delta table would be better for analyzing ticket trends over time.

### What feature would you add next?

**User Authentication & Assignment**: Implement proper user authentication so that:
- Users can only see tickets they created or are assigned to
- Support staff can be assigned to tickets
- Role-based access control (user vs support vs admin)
- Email notifications when tickets are updated or assigned

This would make it a production-ready support system where tickets can be properly routed and tracked.

## Architecture Diagram

```
┌─────────────────┐
│   Streamlit     │
│   Frontend      │
└────────┬────────┘
         │
         │ psycopg3
         │
         v
┌─────────────────┐      ┌──────────────────┐
│  Lakebase       │◄─────┤  Service         │
│  PostgreSQL     │      │  Principal       │
│  Database       │      │  (OAuth)         │
└─────────────────┘      └──────────────────┘
    │
    ├── tickets table
    └── ticket_messages table
```

## 🚫 Troubleshooting

### ❌ "Database credentials not configured" Error

If you see this error after restarting your app:

```
⚠️ Database credentials not configured
Missing environment variables: DB_HOST, DB_DATABASE, DB_USER, DB_PASSWORD
```

**Quick Fix**: Your credentials need to be configured in Databricks Secrets.

🚀 **See [QUICKSTART.md](QUICKSTART.md)** for detailed step-by-step instructions.

**TL;DR:**
```bash
# Option 1: Automated setup
./setup_secrets.sh

# Option 2: Python setup
python setup_secrets.py

# Option 3: Manual CLI
databricks secrets create-scope lakebase
echo "your_host" | databricks secrets put-secret lakebase db-host
echo "your_database" | databricks secrets put-secret lakebase db-database
echo "your_user" | databricks secrets put-secret lakebase db-user
echo "your_password" | databricks secrets put-secret lakebase db-password

# Then redeploy
databricks apps deploy support-ticketing-app
databricks apps start support-ticketing-app
```

### Other Common Issues

**App won't start after deployment:**
- Check logs: `databricks apps logs support-ticketing-app`
- Verify secrets exist: `databricks secrets list --scope lakebase`
- Try force redeploy: `databricks apps deploy support-ticketing-app --force`

**Connection timeouts:**
- Verify Lakebase endpoint is running
- Check network connectivity from Databricks workspace
- Ensure database user has proper permissions

**See Also:**
- 🔒 [SECURITY.md](SECURITY.md) - Security documentation and credential rotation
- 🚀 [QUICKSTART.md](QUICKSTART.md) - Detailed setup and troubleshooting guide

## Additional Notes

- The app uses connection caching (`@st.cache_resource`) to reuse database connections
- All SQL queries use parameterized statements to prevent SQL injection
- The app automatically refreshes (`st.rerun()`) after mutations to show updated data
- Foreign key constraints ensure referential integrity between tickets and messages
- Indexes on `status` and `ticket_id` optimize common queries

## Connection Details for Reference

```python
Host: ep-billowing-shadow-d8fs5dsf.database.us-east-2.cloud.databricks.com
Database: databricks_postgres
Project: support-ticketing-system
Branch: production
```

## License

This project was created as part of the Databricks Boot Camp Day 1 homework assignment.