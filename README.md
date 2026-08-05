# Support Ticketing System - Databricks Lakebase App

## Overview

This is a complete support ticketing system built with:
- **Backend**: Databricks Lakebase (PostgreSQL-compatible autoscaling database)
- **Frontend**: Streamlit
- **Deployment**: Databricks Apps

## Features

### Core Requirements (✅ All Implemented)

1. **View All Support Tickets** - Browse tickets with filtering by status
2. **Select Ticket and View Messages** - Expandable ticket details with message history
3. **Create New Ticket** - Form to create tickets with title, description, priority, and category
4. **Add Message to Ticket** - Add messages to existing tickets
5. **Update Ticket Status** - Change status between open, in_progress, and resolved

### Bonus Features Implemented

- ✅ **Ticket Priority & Category** - Additional metadata for better organization
- ✅ **Status Filtering** - Filter tickets by status (All, Open, In Progress, Resolved)
- ✅ **Input Validation** - Required field validation with error messages
- ✅ **Ticket Statistics** - Dashboard showing counts by status
- ✅ **Visual Design** - Color-coded status badges and organized layout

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

## Deployment Instructions

### Step 1: Navigate to the App Directory

The app was created at `/apps/support-ticketing`. To deploy it, you need to copy the source files:

```bash
# Copy app files to the app directory (run from workspace terminal or CLI)
cp /Workspace/Users/thdf85@gmail.com/projeto-databricks/app.py /Workspace/Users/thdf85@gmail.com/.bundle/support-ticketing/default/files/
cp /Workspace/Users/thdf85@gmail.com/projeto-databricks/app.yaml /Workspace/Users/thdf85@gmail.com/.bundle/support-ticketing/default/files/
cp /Workspace/Users/thdf85@gmail.com/projeto-databricks/requirements.txt /Workspace/Users/thdf85@gmail.com/.bundle/support-ticketing/default/files/
```

### Step 2: Deploy the App

Use the Databricks CLI to deploy:

```bash
apps deploy support-ticketing --source-code-path /Workspace/Users/thdf85@gmail.com/projeto-databricks
```

### Step 3: Check App Status

```bash
apps get support-ticketing --output JSON
```

Look for `"status": "RUNNING"`.

### Step 4: Access the App

The app URL will be available in the output of `apps get` or in the Databricks Apps UI.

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