#!/bin/bash
# Setup script for local development with uv

set -e

echo "🚀 Setting up development environment with uv..."

# Install uv if not already installed
if ! command -v uv &> /dev/null; then
    echo "📦 Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.cargo/bin:$PATH"
fi

echo "✅ uv version: $(uv --version)"

# Create virtual environment and install dependencies
echo "📦 Installing dependencies with uv..."
uv sync

echo "✅ Setup complete!"
echo ""
echo "To activate the virtual environment:"
echo "  source .venv/bin/activate"
echo ""
echo "To run the app locally:"
echo "  uv run streamlit run app.py"
echo ""
echo "To add a new dependency:"
echo "  uv add <package-name>"
echo ""
echo "To update requirements.txt for Databricks deployment:"
echo "  uv pip compile pyproject.toml -o requirements.txt"