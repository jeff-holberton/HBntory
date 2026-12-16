#!/usr/bin/env bash
# Start the whole HBntory app. Ctrl+C stops the MCP server and the web app.
set -e
cd "$(dirname "$0")"

if [ -z "$VIRTUAL_ENV" ]; then
    echo "Activate your venv first, e.g.: source ~/holberton/wsenv/bin/activate"
    exit 1
fi

docker compose -f API_DOCKER/docker-compose.yml up -d
python3 -m product_mcp_server.mcp_server > mcp.log 2>&1 &
MCP_PID=$!
trap 'kill $MCP_PID' EXIT

python3 main.py