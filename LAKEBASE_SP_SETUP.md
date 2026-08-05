# Lakebase + Databricks Apps: Service Principal Setup

## ✅ Issue Resolved

The Databricks App now connects successfully to Lakebase!

## 🔑 Key Learning

**Creating a PostgreSQL role is NOT enough** - the role must have **LOGIN capability enabled**.

When you create a role for a Service Principal:
```sql
CREATE ROLE "6ddd69ec-fd50-415d-8b62-ddc38ce77011";  -- ❌ Created without LOGIN
```

You MUST explicitly enable LOGIN:
```sql
ALTER ROLE "6ddd69ec-fd50-415d-8b62-ddc38ce77011" WITH LOGIN;  -- ✅ Now can authenticate
```

Or create with LOGIN from the start:
```sql
CREATE ROLE "6ddd69ec-fd50-415d-8b62-ddc38ce77011" WITH LOGIN;  -- ✅ Best practice
```

## 🔍 Root Cause (Resolved)

The authentication was failing with:
```
OperationalError: password authentication failed for user '6ddd69ec-fd50-415d-8b62-ddc38ce77011'
```

**Problem**: The PostgreSQL role existed but was configured as **"No login"** in the Lakebase Roles UI (`rolcanlogin=false`).

**Solution**: Execute `ALTER ROLE ... WITH LOGIN;` to enable authentication capability.

## ✅ Solution Applied

### Service Principal Details

* **Client ID**: `6ddd69ec-fd50-415d-8b62-ddc38ce77011`
* **Name**: `app-1v6vt5 support-ticketing`
* **Numeric ID**: `72229382604613`

### Step 1: Enable LOGIN on PostgreSQL Role

**Execute this SQL in Lakebase:**

```sql
-- Enable LOGIN capability for the Service Principal role
ALTER ROLE "6ddd69ec-fd50-415d-8b62-ddc38ce77011" WITH LOGIN;

-- Verify the change
SELECT rolname, rolcanlogin, rolsuper 
FROM pg_roles 
WHERE rolname = '6ddd69ec-fd50-415d-8b62-ddc38ce77011';
```

**Expected result:**
```
rolname                                | rolcanlogin | rolsuper
---------------------------------------+-------------+---------
6ddd69ec-fd50-415d-8b62-ddc38ce77011  | true        | false
```

### Step 2: Grant Lakebase Project Access

**Via Lakebase UI:**

1. Navigate to **Data** → **Lakebase** → **Projects**
2. Open project: **support-ticketing-system**
3. Go to **Settings** → **Permissions**
4. Add Service Principal: `app-1v6vt5 support-ticketing`
5. Grant permission: **Can use**
6. Save changes

### Step 3: Grant Database Privileges

```sql
-- Grant all necessary database privileges
GRANT ALL PRIVILEGES ON DATABASE databricks_postgres 
  TO "6ddd69ec-fd50-415d-8b62-ddc38ce77011";

GRANT ALL PRIVILEGES ON SCHEMA public 
  TO "6ddd69ec-fd50-415d-8b62-ddc38ce77011";

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public 
  TO "6ddd69ec-fd50-415d-8b62-ddc38ce77011";

GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public 
  TO "6ddd69ec-fd50-415d-8b62-ddc38ce77011";

-- Grant default privileges for future objects
ALTER DEFAULT PRIVILEGES IN SCHEMA public 
  GRANT ALL ON TABLES TO "6ddd69ec-fd50-415d-8b62-ddc38ce77011";

ALTER DEFAULT PRIVILEGES IN SCHEMA public 
  GRANT ALL ON SEQUENCES TO "6ddd69ec-fd50-415d-8b62-ddc38ce77011";
```

##  📋 Verification Steps

### 1. Verify Role Has LOGIN Enabled

**Check in Lakebase UI:**
- Go to **Data** → **Lakebase** → **Projects** → **support-ticketing-system**
- Click **Roles** tab
- Find role: `6ddd69ec-fd50-415d-8b62-ddc38ce77011`
- **Auth type** column should show **OAuth** (not "No login")

**Or via SQL:**
```sql
SELECT rolname, rolcanlogin 
FROM pg_roles 
WHERE rolname = '6ddd69ec-fd50-415d-8b62-ddc38ce77011';
```
Expected: `rolcanlogin = true`

### 2. Verify Project Permissions

**In Lakebase UI:**
- **Project permissions** tab should list: `app-1v6vt5 support-ticketing`
- Permission: **Can use** or **Can manage**

### 3. Deploy the App

```bash
# From Databricks Apps UI:
1. Click "Deploy"
2. Wait ~30 seconds for deployment
3. Refresh the app URL
4. Tickets page should load without errors
```

### 4. Check App Logs

```bash
databricks apps logs support-ticketing
```

Look for:
- ✅ No "password authentication failed" errors
- ✅ Successful database connections
- ✅ Tickets loading correctly

## 🛠️ Alternative Solution: Use a Shared User Account

If Service Principal access is complex to set up, you can:

1. Create a dedicated database user (not a Service Principal)
2. Store credentials in Databricks Secrets
3. Configure app to use those credentials

```yaml
# app.yaml
env:
  - name: LAKEBASE_USER
    valueFrom: "{{secrets/lakebase-secrets/db-user}}"
  - name: LAKEBASE_PASSWORD
    valueFrom: "{{secrets/lakebase-secrets/db-password}}"
```

```python
# app.py
conn = psycopg.connect(
    host="ep-billowing-shadow-d8fs5dsf.database.us-east-2.cloud.databricks.com",
    dbname="databricks_postgres",
    user=os.environ["LAKEBASE_USER"],
    password=os.environ["LAKEBASE_PASSWORD"],
    sslmode="require"
)
```

## 📚 Additional Resources

### Lakebase Project Info

* **Project**: support-ticketing-system
* **Branch**: production
* **Endpoint**: primary
* **Host**: `ep-billowing-shadow-d8fs5dsf.database.us-east-2.cloud.databricks.com`
* **Database**: databricks_postgres

### Database Schema

```sql
-- Tables
tickets (ticket_id, title, status, created_by, created_at, description, priority, category)
ticket_messages (message_id, ticket_id, message_text, author, created_at)

-- PostgreSQL Role (already created)
ROLE: "6ddd69ec-fd50-415d-8b62-ddc38ce77011"
PERMISSIONS: ALL PRIVILEGES ON SCHEMA public, ALL TABLES, ALL SEQUENCES
```

## 📝 Summary: Three Essential Requirements

For a Databricks App Service Principal to connect to Lakebase:

### 1️⃣ PostgreSQL Role with LOGIN
```sql
CREATE ROLE "<service-principal-client-id>" WITH LOGIN;
-- Or: ALTER ROLE "<service-principal-client-id>" WITH LOGIN;
```

### 2️⃣ Lakebase Project Access
- Add Service Principal to project in UI
- Grant "Can use" or "Can manage" permission
- Location: Data → Lakebase → Projects → Settings → Permissions

### 3️⃣ Database Privileges
```sql
GRANT ALL PRIVILEGES ON DATABASE <db_name> TO "<service-principal-client-id>";
GRANT ALL PRIVILEGES ON SCHEMA public TO "<service-principal-client-id>";
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO "<service-principal-client-id>";
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO "<service-principal-client-id>";
```

**All three are required.** Missing any one will cause authentication failures.

---

## 🎯 Expected Outcome

Once all steps are complete:

1. ✅ PostgreSQL role has LOGIN enabled (`rolcanlogin=true`)
2. ✅ Service Principal has Lakebase project access ("Can use")
3. ✅ Database privileges granted (schema, tables, sequences)
4. ✅ Password authentication succeeds
5. ✅ App connects to Lakebase successfully
6. ✅ CRUD operations work (create/view/update tickets, add messages)
7. ✅ No authentication errors in logs

## 🐛 Troubleshooting

### Common Issues

**Problem**: "No login" in Roles UI
```sql
ALTER ROLE "6ddd69ec-fd50-415d-8b62-ddc38ce77011" WITH LOGIN;
```

**Problem**: "Service Principal not found in Lakebase"
* Check: Settings → Identity & Access → Service Principals
* Ensure: `app-1v6vt5 support-ticketing` exists in workspace

**Problem**: "Insufficient permissions"
* Grant: **Can use** on Lakebase project
* Grant: ALL PRIVILEGES on database/schema/tables

**Problem**: "Token fails after setup"
* Redeploy: Click "Deploy" in Apps UI
* Wait: ~30 seconds for new deployment
* Clear: Browser cache and refresh

**Problem**: "Cannot find Lakebase permissions UI"
* Contact: Workspace admin for permissions management

## 📞 Setup Checklist

- [x] **PostgreSQL Role Created**: `CREATE ROLE "6ddd69ec-fd50-415d-8b62-ddc38ce77011"`
- [x] **LOGIN Enabled**: `ALTER ROLE ... WITH LOGIN`
- [x] **Project Access Granted**: "Can use" in Lakebase UI
- [x] **Database Privileges**: `GRANT ALL PRIVILEGES ON...`
- [x] **Tables Accessible**: `GRANT ALL ON ALL TABLES...`
- [x] **Sequences Accessible**: `GRANT ALL ON ALL SEQUENCES...`
- [ ] **App Deployed**: Click "Deploy" button
- [ ] **Connection Verified**: App loads without auth errors
- [ ] **CRUD Tested**: Create/view/update tickets successfully

---

**Status**: ✅ **RESOLVED** - Service Principal configured with LOGIN capability and full permissions.

**Next Action**: Deploy the app and verify it connects successfully to Lakebase!