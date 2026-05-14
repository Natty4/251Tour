#!/bin/bash
# Development setup script

echo "Setting up Tour251 API..."

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements/development.txt

# Copy environment file
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file. Please update it with your API keys."
fi

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

echo "Setup complete! Run 'python manage.py runserver' to start."
