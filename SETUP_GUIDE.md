# Quick Setup Guide

> **🎯 Purpose:** Proof-of-concept support ticketing application for demonstration and grading.

## ⚡ Quick Start (3 Steps)

### Step 1: Configure Database Credentials

The app needs database credentials stored in **Databricks Secrets**.

**Current Credentials (Proof of Concept):**
- Host: `ep-billowing-shadow-d8fs5dsf.database.us-east-2.cloud.databricks.com`
- Database: `databricks_postgres`
- User: `access_db_support_ticket`
- Password: `npg_2phvLNcmG4MB`

**Option A: Automated Setup (Recommended)**
```bash
cd projeto-databricks
python setup_secrets.py
```

When prompted, enter the credentials above.

**Option B: Manual CLI Setup**
```bash
# Create secrets scope
databricks secrets create-scope lakebase

# Add each credential (you'll be prompted to enter the value)
databricks secrets put-secret lakebase db-host
# Paste: ep-billowing-shadow-d8fs5dsf.database.us-east-2.cloud.databricks.com

databricks secrets put-secret lakebase db-database
# Paste: databricks_postgres

databricks secrets put-secret lakebase db-user
# Paste: access_db_support_ticket

databricks secrets put-secret lakebase db-password
# Paste: npg_2phvLNcmG4MB

databricks secrets put-secret lakebase db-port
# Paste: 5432
```

**Verify Setup:**
```bash
databricks secrets list --scope lakebase
```

You should see:
```
Key name
db-host
db-database
db-user
db-password
db-port
```

---

### Step 2: Deploy the App

```bash
databricks apps deploy support-ticketing-app
```

This will:
- Package the application
- Inject secrets as environment variables
- Deploy to Databricks Apps platform

---

### Step 3: Start the App

```bash
databricks apps start support-ticketing-app
```

**Check Status:**
```bash
databricks apps status support-ticketing-app
```

**View Logs (if issues):**
```bash
databricks apps logs support-ticketing-app
```

---

## ✅ Verification

Once running, the app should show:
- ✅ Home page with ticket statistics
- ✅ Management Dashboard with charts
- ✅ Create/View/Update tickets functionality
- ✅ Database Verification page showing live connection

---

## 🔧 Troubleshooting

### Error: "Database credentials not configured"

**Solution:** Run the credential setup again (Step 1)

```bash
python setup_secrets.py
```

Then redeploy:
```bash
databricks apps deploy support-ticketing-app
databricks apps start support-ticketing-app
```

### Error: "Scope already exists"

**Solution:** Update existing secrets:
```bash
databricks secrets put-secret lakebase db-password
# Enter the new password when prompted
```

### App won't start

**Diagnostic Steps:**
1. Check secrets exist: `databricks secrets list --scope lakebase`
2. Check app logs: `databricks apps logs support-ticketing-app`
3. Try force redeploy: `databricks apps deploy support-ticketing-app --force`

---

## 🔑 Changing Credentials (Future)

If you need to use different database credentials:

```bash
# Update the secrets
databricks secrets put-secret lakebase db-host
# Enter new host

databricks secrets put-secret lakebase db-user
# Enter new username

databricks secrets put-secret lakebase db-password
# Enter new password

# Redeploy app to pick up changes
databricks apps deploy support-ticketing-app
databricks apps start support-ticketing-app
```

**No code changes needed!** The app reads credentials from environment variables automatically.

---

## 📚 Additional Documentation

- **[README.md](README.md)** - Complete project documentation
- **[SECURITY.md](SECURITY.md)** - Credential management details
- **[QUICKSTART.md](QUICKSTART.md)** - Detailed troubleshooting guide
- **[FEATURES.md](FEATURES.md)** - Complete feature list

---

## 📦 What's Included

```
proj eto-databricks/
├── app.py              # Main Streamlit application
├── app.yaml            # Databricks App configuration
├── requirements.txt    # Python dependencies
├── setup_secrets.py    # Automated secrets setup script
├── setup_secrets.sh    # Bash secrets setup script
├── README.md           # Main documentation
├── SECURITY.md         # Security guide
├── QUICKSTART.md       # Troubleshooting guide
├── FEATURES.md         # Feature documentation
└── SETUP_GUIDE.md      # This file
```

---

## ✨ Summary

1. **Configure secrets** (one-time): `python setup_secrets.py`
2. **Deploy app**: `databricks apps deploy support-ticketing-app`
3. **Start app**: `databricks apps start support-ticketing-app`

That's it! 🎉

For issues, check [QUICKSTART.md](QUICKSTART.md) or app logs.