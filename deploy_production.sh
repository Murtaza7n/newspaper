#!/bin/bash

# Production Deployment Script for Newspaper Portal
echo "🚀 Starting production deployment..."

# Navigate to project directory
cd /var/www/sanjhnew

# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Apply database migrations
echo "🗄️ Applying database migrations..."
python manage.py migrate

# Collect static files
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput --clear

# Clear cache
echo "🧹 Clearing cache..."
python manage.py clear_cache

# Set proper permissions
echo "🔐 Setting permissions..."
sudo chown -R www-data:www-data /var/www/sanjhnew
sudo chmod -R 755 /var/www/sanjhnew
sudo chmod -R 777 /var/www/sanjhnew/media

# Restart services
echo "🔄 Restarting services..."
sudo systemctl restart gunicorn
sudo systemctl restart nginx

echo "✅ Production deployment completed!"
echo "🌐 Your site should now be working at: https://sanjhnew.sbstechnologies.pk"
