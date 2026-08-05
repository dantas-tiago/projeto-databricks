# 🚀 Quick Start - Fixing "Database credentials not configured" Error

## 🚨 What Happened?

Your app stopped working because:
1. The machine shutdown overnight
2. The Lakebase resource configuration wasn't persisting credentials correctly
3. The app needs credentials to be explicitly configured via **Databricks Secrets**

## ✅ Solution (Choose ONE)

---

### Option 1: Automated Setup (Recommended) 🤖

Run the setup script that will configure everything for you:

```bash
cd projeto-databricks
chmod +x setup_secrets.sh
./setup_secrets.sh
```

You'll be prompted to enter:
- Database Host
- Database Name
- Database User
- Database Password

The script will:
- Create a secrets scope named `lakebase`
- Store all credentials securely
- Show you the next steps

**Then redeploy:**
```bash
databricks apps deploy support-ticketing-app
databricks apps start support-ticketing-app
```

---

### Option 2: Manual Setup 🔧

#### Step 1: Create Secrets Scope
```bash
databricks secrets create-scope lakebase
```

#### Step 2: Store Each Credential
```bash
# Database host
echo "ep-billowing-shadow-d8fs5dsf.database.us-east-2.cloud.databricks.com" | \
  databricks secrets put-secret lakebase db-host

# Database name
echo "databricks_postgres" | \
  databricks secrets put-secret lakebase db-database

# Database user (REPLACE WITH YOUR USER)
echo "your_db_user" | \
  databricks secrets put-secret lakebase db-user

# Database password (REPLACE WITH YOUR PASSWORD)
echo "your_db_password" | \
  databricks secrets put-secret lakebase db-password
```

#### Step 3: Verify Secrets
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
```

#### Step 4: Redeploy App
```bash
databricks apps deploy support-ticketing-app
databricks apps start support-ticketing-app
```

---

### Option 3: UI-Based Setup (If CLI not available) 🖥️

1. **Open Databricks Workspace**
2. **Navigate to**: Settings → Secrets
3. **Create Scope**: Name it `lakebase`
4. **Add Secrets**:
   - Key: `db-host` → Value: Your database host
   - Key: `db-database` → Value: `databricks_postgres`
   - Key: `db-user` → Value: Your database user
   - Key: `db-password` → Value: Your database password
5. **Redeploy app** from the Apps UI

---

## 🔍 Troubleshooting

### Problem: "Scope already exists"
**Solution:**
```bash
# Update existing secrets
echo "new_value" | databricks secrets put-secret lakebase db-password
```

### Problem: "Permission denied"
**Solution:**
- Make sure you have `databricks-cli` configured
- Run: `databricks configure --token`
- Enter your workspace URL and personal access token

### Problem: "Still getting credential error after setup"
**Solution:**
```bash
# 1. Verify secrets exist
databricks secrets list --scope lakebase

# 2. Check app.yaml has correct configuration
cat app.yaml  # Should reference scope 'lakebase'

# 3. Force redeploy
databricks apps stop support-ticketing-app
databricks apps deploy support-ticketing-app --force
databricks apps start support-ticketing-app

# 4. Check logs
databricks apps logs support-ticketing-app
```

---

## 📝 Where Are My Credentials?

If you need to find your Lakebase credentials:

### Via Databricks UI:
1. Go to **SQL** → **SQL Warehouses**
2. Find your Lakebase endpoint
3. Click **Connection Details**
4. Copy the host, database, user

### Via CLI:
```bash
databricks lakebase projects list
databricks lakebase endpoints list --project support-ticketing-system
```

---

## ✅ Verification

After setup, your app should:
1. ✅ Start without errors
2. ✅ Show the home page with ticket statistics
3. ✅ Allow creating/viewing/editing tickets
4. ✅ Show "Database Verification" page with live data

---

## 🔒 Security Notes

✅ **What's Secure Now:**
- Credentials stored in Databricks Secrets (encrypted)
- No passwords in code or git repository
- Secrets only accessible by your app
- Can rotate credentials without code changes

❌ **What Was Insecure Before:**
- Passwords hardcoded in `app.yaml` (FIXED)
- Credentials committed to git history (needs cleanup - see SECURITY.md)

---

## 📞 Need Help?

If you're still stuck:
1. Check the app logs: `databricks apps logs support-ticketing-app`
2. Verify secrets: `databricks secrets list --scope lakebase`
3. Test connection manually with `psql` or Python
4. Review [SECURITY.md](SECURITY.md) for detailed security documentation

---

## 🚀 Quick Commands Reference

```bash
# Setup (one-time)
./setup_secrets.sh

# Deploy & Start
databricks apps deploy support-ticketing-app
databricks apps start support-ticketing-app

# Check Status
databricks apps status support-ticketing-app

# View Logs
databricks apps logs support-ticketing-app

# Stop App
databricks apps stop support-ticketing-app

# List Secrets
databricks secrets list --scope lakebase

# Update a Secret
echo "new_password" | databricks secrets put-secret lakebase db-password
```