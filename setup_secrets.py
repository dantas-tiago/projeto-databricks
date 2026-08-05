#!/usr/bin/env python3
"""
Databricks Secrets Setup Script for Support Ticketing App

This script creates a secrets scope and stores Lakebase credentials securely.

Usage:
    python setup_secrets.py

Requirements:
    pip install databricks-sdk
"""

import os
import sys
import getpass
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.workspace import SecretScope

def print_header():
    print("🔐 Databricks Secrets Setup for Support Ticketing App")
    print("=" * 65)
    print()

def check_databricks_auth():
    """Check if Databricks authentication is configured"""
    try:
        w = WorkspaceClient()
        # Test connection
        w.current_user.me()
        print("✅ Connected to Databricks workspace")
        print()
        return w
    except Exception as e:
        print("❌ Failed to authenticate with Databricks")
        print()
        print("Please configure Databricks CLI:")
        print("  1. Get a personal access token from your workspace")
        print("  2. Set environment variables:")
        print("     export DATABRICKS_HOST=https://your-workspace.cloud.databricks.com")
        print("     export DATABRICKS_TOKEN=your-token")
        print()
        print(f"Error: {e}")
        sys.exit(1)

def create_secrets_scope(w, scope_name="lakebase"):
    """Create secrets scope if it doesn't exist"""
    print(f"📦 Step 1: Creating secrets scope '{scope_name}'...")
    
    try:
        # Check if scope exists
        scopes = list(w.secrets.list_scopes())
        if any(scope.name == scope_name for scope in scopes):
            print(f"⚠️  Scope '{scope_name}' already exists, will update secrets")
        else:
            w.secrets.create_scope(scope=scope_name)
            print(f"✅ Scope '{scope_name}' created")
    except Exception as e:
        print(f"❌ Failed to create scope: {e}")
        sys.exit(1)
    
    print()

def get_credentials():
    """Prompt user for Lakebase credentials"""
    print("🔑 Step 2: Enter Lakebase connection details")
    print()
    
    db_host = input("Database Host (e.g., ep-xxx.database.region.cloud.databricks.com): ").strip()
    if not db_host:
        print("❌ Host is required")
        sys.exit(1)
    
    db_database = input("Database Name (default: databricks_postgres): ").strip()
    if not db_database:
        db_database = "databricks_postgres"
    
    db_user = input("Database User: ").strip()
    if not db_user:
        print("❌ User is required")
        sys.exit(1)
    
    db_password = getpass.getpass("Database Password: ")
    if not db_password:
        print("❌ Password is required")
        sys.exit(1)
    
    print()
    
    return {
        "db-host": db_host,
        "db-database": db_database,
        "db-user": db_user,
        "db-password": db_password
    }

def store_secrets(w, scope_name, secrets):
    """Store secrets in Databricks"""
    print("💾 Step 3: Storing secrets...")
    
    for key, value in secrets.items():
        try:
            w.secrets.put_secret(
                scope=scope_name,
                key=key,
                string_value=value
            )
            print(f"✅ Stored {key}")
        except Exception as e:
            print(f"❌ Failed to store {key}: {e}")
            sys.exit(1)
    
    print()

def verify_secrets(w, scope_name):
    """Verify all secrets were stored"""
    print("🔍 Step 4: Verifying secrets...")
    
    try:
        secrets = list(w.secrets.list_secrets(scope=scope_name))
        secret_keys = [s.key for s in secrets]
        
        expected_keys = ["db-host", "db-database", "db-user", "db-password"]
        
        for key in expected_keys:
            if key in secret_keys:
                print(f"✅ Found {key}")
            else:
                print(f"❌ Missing {key}")
        
        print()
        
        if all(key in secret_keys for key in expected_keys):
            return True
        else:
            print("⚠️  Some secrets are missing")
            return False
            
    except Exception as e:
        print(f"❌ Failed to verify secrets: {e}")
        return False

def print_next_steps():
    """Print next steps for the user"""
    print("🎉 All secrets configured successfully!")
    print()
    print("📋 Next steps:")
    print("  1. Deploy your app:")
    print("     databricks apps deploy support-ticketing-app")
    print()
    print("  2. Start your app:")
    print("     databricks apps start support-ticketing-app")
    print()
    print("  3. Check app status:")
    print("     databricks apps status support-ticketing-app")
    print()
    print("🔒 Security notes:")
    print("  - Secrets are encrypted at rest")
    print("  - Only the app has access to these secrets")
    print("  - To update a secret, re-run this script")
    print("  - To view secrets: databricks secrets list --scope lakebase")
    print("  - To delete secrets: databricks secrets delete-scope lakebase")
    print()

def main():
    """Main setup function"""
    print_header()
    
    # Step 1: Check Databricks authentication
    w = check_databricks_auth()
    
    # Step 2: Create secrets scope
    scope_name = "lakebase"
    create_secrets_scope(w, scope_name)
    
    # Step 3: Get credentials from user
    secrets = get_credentials()
    
    # Step 4: Store secrets
    store_secrets(w, scope_name, secrets)
    
    # Step 5: Verify secrets
    success = verify_secrets(w, scope_name)
    
    # Step 6: Print next steps
    if success:
        print_next_steps()
        sys.exit(0)
    else:
        print("❌ Setup incomplete. Please check errors above.")
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        print("⚠️  Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print()
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)