# Cadence Deployment Guide

## Development vs Production

### Development (Current Setup)
- Single-threaded Uvicorn server
- Hot reload enabled
- SQLite ChromaDB
- Good for testing and development

### Production
- Multi-worker Uvicorn setup
- Persistent storage
- Error logging
- Background task support
- HTTPS support

---

## Local Production Setup

### 1. Create Production Virtual Environment

```bash
cd /Users/saikrishnapuranam/Downloads/Cadence

# Create separate venv for production
python3.11 -m venv venv-prod
source venv-prod/bin/activate

# Install with production dependencies
pip install -r requirements.txt
pip install gunicorn supervisor  # Optional: for process management
```

### 2. Create Production .env

```bash
cp .env.example .env.prod
```

Edit `.env.prod`:
```
GROQ_API_KEY=your_groq_key
CHROMA_DB_PATH=/var/cadence/db
DOCS_PATH=/var/cadence/docs
HOST=0.0.0.0
PORT=8000
```

### 3. Run with Gunicorn (Multi-worker)

```bash
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --host 0.0.0.0 \
  --port 8000 \
  --access-logfile /var/log/cadence/access.log \
  --error-logfile /var/log/cadence/error.log
```

### 4. Create Systemd Service

Create `/etc/systemd/system/cadence.service`:

```ini
[Unit]
Description=Cadence AI Video Editor
After=network.target

[Service]
Type=notify
User=cadence
WorkingDirectory=/path/to/Cadence
Environment="PATH=/path/to/Cadence/venv-prod/bin"
EnvironmentFile=/path/to/Cadence/.env.prod
ExecStart=/path/to/Cadence/venv-prod/bin/gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --host 0.0.0.0 \
  --port 8000 \
  --access-logfile /var/log/cadence/access.log \
  --error-logfile /var/log/cadence/error.log

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable cadence
sudo systemctl start cadence
sudo systemctl status cadence
```

---

## Docker Deployment

### Dockerfile

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

# Install FFmpeg
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create non-root user
RUN useradd -m cadence && chown -R cadence:cadence /app
USER cadence

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Run with gunicorn
CMD ["gunicorn", "main:app", \
     "--workers", "4", \
     "--worker-class", "uvicorn.workers.UvicornWorker", \
     "--bind", "0.0.0.0:8000"]
```

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  cadence:
    build: .
    ports:
      - "8000:8000"
    environment:
      - GROQ_API_KEY=${GROQ_API_KEY}
      - CHROMA_DB_PATH=/data/cadence_db
      - DOCS_PATH=/app/cadence/docs
    volumes:
      - cadence_data:/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

volumes:
  cadence_data:
```

### Build and Run

```bash
# Build image
docker build -t cadence:latest .

# Run container
docker run -d \
  -p 8000:8000 \
  -e GROQ_API_KEY=your_key \
  -v cadence_data:/data \
  --name cadence \
  cadence:latest

# Or with docker-compose
docker-compose up -d

# View logs
docker-compose logs -f cadence

# Stop
docker-compose down
```

---

## Cloud Deployment

### AWS EC2

1. **Create EC2 Instance**
   - AMI: Ubuntu 22.04
   - Type: t3.medium or larger
   - Security group: Allow ports 22, 80, 443, 8000

2. **Install Dependencies**
   ```bash
   sudo apt update && sudo apt upgrade -y
   sudo apt install -y python3.11 python3.11-venv ffmpeg git nginx
   ```

3. **Deploy Application**
   ```bash
   git clone <your-repo> /opt/cadence
   cd /opt/cadence
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. **Setup Nginx Reverse Proxy**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

5. **Enable HTTPS with Let's Encrypt**
   ```bash
   sudo apt install certbot python3-certbot-nginx
   sudo certbot --nginx -d your-domain.com
   ```

### Heroku

1. **Create `Procfile`**
   ```
   web: gunicorn main:app --worker-class uvicorn.workers.UvicornWorker --workers 4
   ```

2. **Create `runtime.txt`**
   ```
   python-3.11.0
   ```

3. **Deploy**
   ```bash
   git push heroku main
   heroku config:set GROQ_API_KEY=your_key
   ```

### Google Cloud Run

```bash
gcloud run deploy cadence \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GROQ_API_KEY=your_key
```

---

## Performance Optimization

### 1. Use Gunicorn with Multiple Workers

```bash
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --max-requests 1000 \
  --max-requests-jitter 100 \
  --timeout 120
```

### 2. Add Caching Layer (Redis)

```python
import redis
from functools import lru_cache

redis_client = redis.Redis(host='localhost', port=6379, db=0)

@app.post("/cut")
async def cut_endpoint(request: CutRequest):
    # Check cache
    cache_key = f"cut:{request.video_path}:{request.genre}:{request.mood}"
    cached = redis_client.get(cache_key)
    if cached:
        return json.loads(cached)
    
    # Process and cache
    result = run_agent(...)
    redis_client.setex(cache_key, 3600, json.dumps(result))  # 1 hour TTL
    return result
```

### 3. Database Optimization

For ChromaDB in production:

```python
# Use persistent storage with optimization
settings = Settings(
    chroma_db_impl="duckdb+parquet",
    persist_directory="/var/cadence/db",
    anonymized_telemetry=False,
    allow_reset=True,
    chroma_memory_cache_size=None  # Use disk cache
)
```

### 4. Load Balancing

With Nginx:

```nginx
upstream cadence_backend {
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
    server 127.0.0.1:8003;
    server 127.0.0.1:8004;
}

server {
    listen 80;
    server_name api.cadence.com;

    location / {
        proxy_pass http://cadence_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Monitoring and Logging

### 1. Application Logging

Create `logging_config.py`:

```python
import logging
import logging.handlers

def setup_logging(log_file="/var/log/cadence/app.log"):
    logger = logging.getLogger("cadence")
    logger.setLevel(logging.DEBUG)
    
    # File handler
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger
```

Use in main.py:

```python
from logging_config import setup_logging

logger = setup_logging()

@app.on_event("startup")
async def startup():
    logger.info("Cadence starting up")
    # ... rest of startup code
```

### 2. Health Monitoring

```bash
# Monitor service status
watch -n 5 'curl -s http://localhost:8000/health'

# Monitor logs
tail -f /var/log/cadence/error.log

# Monitor resource usage
top -p $(pgrep -f gunicorn)
```

### 3. Metrics Collection

Add Prometheus metrics:

```python
from prometheus_client import Counter, Histogram, generate_latest
import time

cut_requests = Counter('cadence_cut_requests_total', 'Total cut requests')
cut_duration = Histogram('cadence_cut_duration_seconds', 'Cut processing duration')

@app.post("/cut")
async def cut_endpoint(request: CutRequest):
    cut_requests.inc()
    
    with cut_duration.time():
        result = run_agent(...)
    
    return result

@app.get("/metrics")
async def metrics():
    return generate_latest()
```

---

## Maintenance

### 1. Database Maintenance

```bash
# Backup ChromaDB
tar -czf cadence_db_backup.tar.gz /var/cadence/db

# Vacuum/optimize
python -c "
from cadence.rag.ingest import get_chromadb_client
client = get_chromadb_client()
# ChromaDB handles this automatically
"
```

### 2. Log Rotation

```bash
# Configure logrotate
cat > /etc/logrotate.d/cadence << EOF
/var/log/cadence/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
}
EOF
```

### 3. Update Dependencies

```bash
# Monthly security updates
pip list --outdated
pip install --upgrade -r requirements.txt

# Test before deploying
python -m pytest tests/

# Deploy updates
git pull
systemctl restart cadence
```

---

## Troubleshooting

### High Memory Usage

```bash
# Reduce worker count
# Or add memory limits in docker
# Or use different worker class:
# --worker-class sync (instead of uvicorn)
```

### Slow Responses

```bash
# Check logs
tail -f /var/log/cadence/error.log

# Monitor system resources
htop

# Check ChromaDB performance
du -h /var/cadence/db

# Increase timeouts if needed
# In gunicorn: --timeout 300
```

### Crashed Workers

```bash
# Restart service
sudo systemctl restart cadence

# Or with docker
docker-compose restart cadence
```

---

## Backup and Recovery

### Regular Backups

```bash
#!/bin/bash
# cadence_backup.sh

BACKUP_DIR="/backups/cadence"
DB_PATH="/var/cadence/db"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup database
tar -czf $BACKUP_DIR/db_$TIMESTAMP.tar.gz $DB_PATH

# Keep only last 7 days
find $BACKUP_DIR -name "db_*.tar.gz" -mtime +7 -delete

echo "Backup completed: $BACKUP_DIR/db_$TIMESTAMP.tar.gz"
```

Schedule with cron:
```bash
0 2 * * * /opt/cadence/cadence_backup.sh
```

### Recovery

```bash
# Restore backup
cd /var/cadence
tar -xzf /backups/cadence/db_20240115_020000.tar.gz

# Restart service
sudo systemctl restart cadence
```

---

## Security Checklist

- [ ] Set strong `GROQ_API_KEY`
- [ ] Use HTTPS in production
- [ ] Restrict API access with authentication (optional)
- [ ] Keep dependencies updated
- [ ] Run with non-root user
- [ ] Configure firewall
- [ ] Regular backups
- [ ] Monitor logs for errors
- [ ] Use environment variables for secrets
- [ ] Enable rate limiting for production

---

## Support

For deployment issues:
1. Check systemd logs: `journalctl -u cadence -f`
2. Check error logs: `tail -f /var/log/cadence/error.log`
3. Test endpoint: `curl http://localhost:8000/health`
4. Verify FFmpeg: `ffmpeg -version`
5. Check API key: `echo $GROQ_API_KEY`
