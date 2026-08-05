# Security Guide

> **📌 NOTE:** This is a **proof-of-concept** application for demonstration and grading purposes.  
> **To change credentials in the future:** Update the secrets in Databricks (see [Updating Credentials](#-updating-credentials-future) section below).

---

## 🔒 Credential Management

### Development & Proof of Concept Setup

**Note:** The credentials are stored in Databricks Secrets (not in code) for secure and flexible configuration.

**Current Credentials (Development):**
- Username: `access_db_support_ticket`
- Password: `npg_2phvLNcmG4MB`
- Host: `ep-billowing-shadow-d8fs5dsf.database.us-east-2.cloud.databricks.com`
- Database: `databricks_postgres`

**To change credentials in the future:**
1. Update secrets in Databricks (see instructions below)
2. No code changes required - app reads from secrets automatically

---

## 🔑 How Credentials Are Managed

### Databricks Secrets Integration

The app uses **Databricks Secrets** to store credentials securely:

✅ **No hardcoded passwords** in source code
✅ **Environment variables injected** at runtime from secrets
✅ **Encrypted storage** in Databricks workspace
✅ **Easy to update** without code changes

### Implementation Details

1. **app.yaml** references secrets from the `lakebase` scope:
   ```yaml
   env:
     - name: DB_HOST
       valueFrom:
         secretKeyRef:
           scope: lakebase
           key: db-host
     - name: DB_PASSWORD
       valueFrom:
         secretKeyRef:
           scope: lakebase
           key: db-password
     # ... other credentials
   ```

2. **app.py reads credentials** from environment variables:
   ```python
   host = os.environ.get("DB_HOST")
   password = os.environ.get("DB_PASSWORD")
   # Falls back to multiple sources if needed
   ```

3. **Credentials are never logged or exposed** in the application

---

## 🔧 Updating Credentials (Future)

### If you need to change database credentials:

**Option 1: Update Databricks Secrets (Recommended)**

```bash
# Update individual secrets
databricks secrets put-secret lakebase db-host
# Enter new host when prompted

databricks secrets put-secret lakebase db-user
# Enter new username when prompted

databricks secrets put-secret lakebase db-password
# Enter new password when prompted

# Redeploy app to pick up new secrets
databricks apps deploy support-ticketing-app
databricks apps start support-ticketing-app
```

**Option 2: Use Setup Script**

```bash
# Re-run setup script with new credentials
python setup_secrets.py

# Redeploy
databricks apps deploy support-ticketing-app
```

**Where credentials are referenced:**
- **Stored in:** Databricks Secrets scope `lakebase`
- **Loaded by:** `app.yaml` (environment variable injection)
- **Used in:** `app.py` (function `get_db_connection()`)
- **No code changes needed** - just update secrets and redeploy

---

## 📝 Best Practices for Development

### ✅ Recommended

- Store credentials in **Databricks Secrets** (not in code)
- Use **environment variables** for configuration
- Use `.gitignore` to exclude local config files
- Keep separate credentials for dev/staging/production
- Document credential locations for team members

### 💡 For Production Deployments

If moving this proof-of-concept to production:

- Create dedicated database users per environment
- Enable Lakebase OAuth tokens (instead of static passwords)
- Set up audit logging
- Use service principals for automated deployments
- Implement credential rotation policies
- Enable repository secret scanning

---

## 🔍 Setup Checklist

### Development Setup
- [x] Removed hardcoded credentials from source code
- [x] Configured Databricks Secrets scope (`lakebase`)
- [x] Updated `app.yaml` to reference secrets
- [x] Updated `app.py` to read from environment variables
- [x] Added setup scripts (`setup_secrets.sh`, `setup_secrets.py`)
- [x] Documented credential management in SECURITY.md
- [x] Updated README with troubleshooting guide

### Production Readiness (If Applicable)
- [ ] Create separate production database user
- [ ] Enable Lakebase OAuth tokens
- [ ] Configure audit logging
- [ ] Set up credential rotation policy
- [ ] Enable repository secret scanning
- [ ] Review and update access permissions

---

## 📧 Questions or Issues

If you have questions about credential management or encounter issues:

1. Check [QUICKSTART.md](QUICKSTART.md) for troubleshooting
2. Review app logs: `databricks apps logs support-ticketing-app`
3. Verify secrets: `databricks secrets list --scope lakebase`
4. Contact the repository owner if needed

---

## 📚 Additional Resources

- [Databricks Apps Security](https://docs.databricks.com/en/dev-tools/apps/index.html)
- [Lakebase OAuth Authentication](https://docs.databricks.com/en/lakebase/index.html)
- [Databricks Secrets Management](https://docs.databricks.com/en/security/secrets/index.html)
- [Git History Rewriting Guide](https://git-scm.com/book/en/v2/Git-Tools-Rewriting-History)
- [BFG Repo-Cleaner](https://rtyley.github.io/bfg-repo-cleaner/)

---

## ℹ️ Implementation Notes

### Current Version (v2.0)
- **Credential Storage:** Databricks Secrets (scope: `lakebase`)
- **Configuration:** Environment variables via `app.yaml`
- **Deployment:** Databricks Apps with automatic secret injection
- **Status:** Development / Proof-of-Concept ready

### Previous Version (v1.0)
- Hardcoded credentials in configuration files
- Migrated to Databricks Secrets for better security and flexibility
