# Gunicorn configuration for Newspaper Portal
# Place this in /var/www/sanjhnew/gunicorn_config.py

bind = "unix:/var/www/sanjhnew/sanjhnew.sock"
workers = 3
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
timeout = 30
keepalive = 2
preload_app = True
accesslog = "/var/log/gunicorn/access.log"
errorlog = "/var/log/gunicorn/error.log"
loglevel = "info"
user = "www-data"
group = "www-data"
