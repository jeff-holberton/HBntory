#!/usr/bin/env bash
# One-time setup: install packages and build the database.
set -e
cd "$(dirname "$0")"

if [ -z "$VIRTUAL_ENV" ]; then
    echo "Activate your venv first, e.g.: source ~/holberton/wsenv/bin/activate"
    exit 1
fi

pip install -q -r requirements.txt
docker compose -f API_DOCKER/docker-compose.yml up -d --build
mkdir -p backoffice/data

if [ -f backoffice/data/inventory.db ]; then
    echo "Database already exists; delete backoffice/data/inventory.db to rebuild it."
else
    python3 -m backoffice.utils.create_table
    echo "Database created."
fi