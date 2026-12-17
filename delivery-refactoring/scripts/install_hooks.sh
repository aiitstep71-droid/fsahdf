#!/usr/bin/env bash
set -e

HOOK_PATH=".git/hooks/pre-commit"
cat <<'EOF' > "$HOOK_PATH"
#!/usr/bin/env bash
set -e

echo "Running Ruff check..."
ruff check src tests

echo "Running Ruff format check..."
ruff format --check src tests

echo "Running pytest..."
pytest -q
EOF

chmod +x "$HOOK_PATH"
echo "pre-commit hook installed successfully."