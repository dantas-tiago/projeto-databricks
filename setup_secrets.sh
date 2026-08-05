#!/bin/bash
# Setup script for Databricks Secrets
# This script creates a secrets scope and stores Lakebase credentials securely

set -e

echo "🔐 Databricks Secrets Setup for Support Ticketing App"
echo "====================================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if databricks CLI is installed
if ! command -v databricks &> /dev/null; then
    echo -e "${RED}❌ Databricks CLI not found${NC}"
    echo "Please install it: pip install databricks-cli"
    exit 1
fi

echo -e "${GREEN}✅ Databricks CLI found${NC}"
echo ""

# Step 1: Create secrets scope
echo "📦 Step 1: Creating secrets scope 'lakebase'..."
if databricks secrets list-scopes 2>&1 | grep -q "lakebase"; then
    echo -e "${YELLOW}⚠️  Scope 'lakebase' already exists, skipping creation${NC}"
else
    databricks secrets create-scope lakebase
    echo -e "${GREEN}✅ Scope 'lakebase' created${NC}"
fi
echo ""

# Step 2: Prompt for credentials
echo "🔑 Step 2: Enter Lakebase connection details"
echo ""

read -p "Database Host (e.g., ep-xxx.database.us-east-2.cloud.databricks.com): " DB_HOST
read -p "Database Name (default: databricks_postgres): " DB_DATABASE
DB_DATABASE=${DB_DATABASE:-databricks_postgres}
read -p "Database User: " DB_USER
read -sp "Database Password: " DB_PASSWORD
echo ""
echo ""

# Step 3: Store secrets
echo "💾 Step 3: Storing secrets..."

echo "$DB_HOST" | databricks secrets put-secret lakebase db-host
echo -e "${GREEN}✅ Stored db-host${NC}"

echo "$DB_DATABASE" | databricks secrets put-secret lakebase db-database
echo -e "${GREEN}✅ Stored db-database${NC}"

echo "$DB_USER" | databricks secrets put-secret lakebase db-user
echo -e "${GREEN}✅ Stored db-user${NC}"

echo "$DB_PASSWORD" | databricks secrets put-secret lakebase db-password
echo -e "${GREEN}✅ Stored db-password${NC}"

echo ""
echo -e "${GREEN}🎉 All secrets configured successfully!${NC}"
echo ""
echo "📋 Next steps:"
echo "  1. Verify secrets: databricks secrets list --scope lakebase"
echo "  2. Deploy your app: databricks apps deploy support-ticketing-app"
echo "  3. Start your app: databricks apps start support-ticketing-app"
echo ""
echo "🔒 Security notes:"
echo "  - Secrets are encrypted at rest"
echo "  - Only the app has access to these secrets"
echo "  - To update a secret, re-run this script"
echo "  - To delete secrets: databricks secrets delete-scope lakebase"
echo ""