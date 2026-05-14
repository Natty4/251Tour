#!/bin/bash
# Production deployment script

echo "Deploying Tour251 API to production..."

# Install production dependencies
pip install -r requirements/production.txt

# Collect static files
python manage.py collectstatic --noinput

# Run migrations
python manage.py migrate

# Start gunicorn
gunicorn config.wsgi:application     --bind 0.0.0.0:8000     --workers 4     --worker-class sync     --access-logfile logs/access.log     --error-logfile logs/error.log     --capture-output     --enable-stdio-inheritance
