#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e

# Function to wait for the database
function wait_for_db() {
    echo "Waiting for PostgreSQL..."
    # Extract host and port from DATABASE_URL
    # Expected format: postgres://user:pass@host:port/db
    DB_HOST=$(echo $DATABASE_URL | sed -e 's|.*@||' -e 's|:.*||')
    DB_PORT=$(echo $DATABASE_URL | sed -e 's|.*:||' -e 's|/.*||')

    while ! nc -z $DB_HOST $DB_PORT; do
      sleep 0.1
    done
    echo "PostgreSQL started"
}

# Wait for DB only if not in testing/CI
if [ "$DATABASE_URL" != "" ]; then
    wait_for_db
fi

# Apply database migrations
echo "Applying database migrations..."
python manage.py migrate

# Start server
echo "Starting server..."
exec python manage.py runserver 0.0.0.0:8000
