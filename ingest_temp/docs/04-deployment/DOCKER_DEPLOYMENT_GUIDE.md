# NiceGUI Migration Procedure - Complete Deployment Guide

**Date:** 2025-12-31
**Branch:** `feature/nicegui-modernization` (LATEST)
**Status:** ✅ SUCCESSFUL on local dev
**Target:** Test servers → Production

---

## Executive Summary

Successfully migrated from Streamlit (port 8501) to NiceGUI + FastAPI (port 8081) architecture.

**Key Changes:**
- ✅ NiceGUI 3.4.1 + FastAPI as new UI framework
- ✅ Port changed: 8501 (Streamlit) → 8081 (NiceGUI)
- ✅ Qdrant vector database (port 6333)
- ✅ Ollama AI server (port 11435)
- ✅ All containers running successfully

---

## Pre-Migration Checklist

- [ ] Backup current production database
- [ ] Notify users of downtime window
- [ ] Verify test server access
- [ ] Check Docker and docker-compose versions
- [ ] Ensure port 8081 is available (check for conflicts)

---

## Step-by-Step Migration Procedure

### 1. Pull Latest Code from GitHub

```bash
# Navigate to project directory
cd /home/[user]/programowanie/picker_optimization

# Fetch all remote branches
git fetch --all --prune

# Checkout the NiceGUI modernization branch
git checkout feature/nicegui-modernization

# Verify you're on the correct commit
git log --oneline -5
# Expected: ddf51c0 feat(wave-planning): add constraint tracking...
```

**Expected Output:**
```
Switched to branch 'feature/nicegui-modernization'
```

---

### 2. Handle Port Conflicts (CRITICAL)

**Check for port conflicts:**
```bash
# Check if port 8080/8081 is in use
ss -tulpn | grep -E ':(8080|8081)'

# If ollama-webui snap is running on 8080:
sudo snap stop ollama-webui  # (optional - if installed)

# Or edit docker-compose.yml to use different port
```

**Port Configuration:**
- **Local Dev**: 8081 (due to ollama-webui snap on 8080)
- **Test/Prod**: 8080 (recommended - standard HTTP alternate port)

---

### 3. Stop Existing Containers

```bash
# Stop all running containers
docker-compose down --remove-orphans

# Verify all containers stopped
docker ps -a | grep picker

# Expected: No picker_* containers running
```

**Expected Output:**
```
Container picker_ollama  Stopped
Container picker_qdrant  Stopped
Container picker_optimization_admin  Stopped  # (old Streamlit container)
Container picker_optimization_app  Stopped
Network picker_optimization_default  Removed
```

---

### 4. Pull Latest Docker Images

```bash
# Pull latest images for Qdrant and Ollama
docker-compose pull

# Expected: Latest versions downloaded
# - qdrant/qdrant:latest
# - ollama/ollama:latest
```

**Expected Output:**
```
qdrant Pulled
ollama Pulled
```

---

### 5. Build New Application Image

```bash
# Build the NiceGUI application image
docker-compose build

# This will:
# - Install Python 3.12.11
# - Install all requirements (NiceGUI, FastAPI, uvicorn, etc.)
# - Copy application code
# - Set up entry point

# Build takes ~5-10 minutes (depending on cache)
```

**Expected Output:**
```
Successfully built [image_id]
Successfully tagged picker_optimization-app
```

---

### 6. Start All Containers

```bash
# Start containers in detached mode
docker-compose up -d 2>&1 | tee /tmp/docker-compose-up.log

# Verify all containers started
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

**Expected Output:**
```
NAMES                     STATUS         PORTS
picker_qdrant             Up 5 seconds   0.0.0.0:6333->6333/tcp
picker_optimization_app   Up 5 seconds   0.0.0.0:8081->8080/tcp
picker_ollama             Up 5 seconds   0.0.0.0:11435->11434/tcp
```

---

### 7. Verify Container Logs

```bash
# Check application logs
docker logs picker_optimization_app --tail 50

# Expected: Uvicorn started, no errors
# INFO:     Uvicorn running on http://0.0.0.0:8080 (Press CTRL+C to quit)
# INFO:     Application startup complete.

# Check Qdrant logs
docker logs picker_qdrant --tail 20

# Check Ollama logs
docker logs picker_ollama --tail 20
```

**Expected Output (App):**
```
INFO:     Uvicorn running on http://0.0.0.0:8080
INFO:     Started server process [8]
INFO:     Application startup complete.
```

---

### 8. Test NiceGUI Interface

```bash
# Test HTTP response
curl -I http://localhost:8081

# Expected: HTTP/1.1 200 OK

# Test UI loads
curl -s http://localhost:8081 | head -50
# Expected: <!DOCTYPE html> with NiceGUI assets
```

**Manual Test:**
1. Open browser: `http://localhost:8081` (or server IP)
2. Verify main page loads with navigation
3. Test:
   - Warehouse Setup page
   - Upload & Convert page
   - Wave Planning page
   - AI Assistant (Chat) page

---

### 9. Verify All Services

#### Qdrant (Vector Database)
```bash
curl http://localhost:6333/collections
# Expected: {"result":{"collections":[...]}, "status":"ok"}
```

#### Ollama (AI Server)
```bash
curl http://localhost:11435/api/tags
# Expected: {"models":[...]}
```

#### NiceGUI Application
```bash
curl -s http://localhost:8081 | grep -i nicegui
# Expected: NiceGUI version 3.4.1 references
```

---

### 10. Post-Migration Validation

**Functional Tests:**
- [ ] Upload layout_operations file
- [ ] Run location conversion
- [ ] View conversion results
- [ ] Generate distance matrix
- [ ] Create test wave
- [ ] Ask AI assistant a question
- [ ] Download wave results

**Performance Check:**
- [ ] Page load time < 2 seconds
- [ ] Distance matrix generation < 10 seconds
- [ ] Wave planning < 30 seconds

---

## Rollback Procedure (If Needed)

If migration fails, rollback to Streamlit:

```bash
# Stop NiceGUI containers
docker-compose down

# Switch to streamlit-maintenance branch
git checkout streamlit-maintenance

# Start old Streamlit containers
docker-compose up -d

# Verify Streamlit running on port 8501
curl http://localhost:8501
```

---

## Common Issues & Solutions

### Issue 1: Port Already in Use

**Symptom:**
```
Error: failed to bind host port for 0.0.0.0:8080:172.18.0.2:8080/tcp: address already in use
```

**Solution:**
```bash
# Find process using port
ss -tulpn | grep :8080

# Kill process (example: ollama-webui snap)
sudo snap stop ollama-webui

# Or change port in docker-compose.yml
```

---

### Issue 2: Container Exits Immediately

**Symptom:**
```
Container picker_optimization_app  Exited (1)
```

**Solution:**
```bash
# Check logs for error
docker logs picker_optimization_app

# Common causes:
# - Missing .env file
# - Missing config files
# - Python import errors

# Fix and restart
docker-compose restart app
```

---

### Issue 3: Qdrant Storage Permission Error

**Symptom:**
```
Error: Permission denied: /qdrant/storage
```

**Solution:**
```bash
# Fix permissions
sudo chown -R 1000:1000 data/qdrant_storage

# Restart
docker-compose restart qdrant
```

---

### Issue 4: Ollama Models Not Found

**Symptom:**
```
Error: model "qwen2.5-coder:3b" not found
```

**Solution:**
```bash
# Pull missing models
docker exec -it picker_ollama ollama pull qwen2.5-coder:3b
docker exec -it picker_ollama ollama pull nomic-embed-text
```

---

## Environment-Specific Configuration

### Local Development
- Port: 8081 (to avoid conflict with ollama-webui on 8080)
- Hot-reload: Enabled (uvicorn --reload)
- Debug mode: Enabled

### Test Server
- Port: 8080 (standard)
- Hot-reload: Disabled
- Debug mode: Enabled
- Logging: INFO level

### Production
- Port: 8080
- Hot-reload: Disabled
- Debug mode: Disabled
- Logging: WARNING level
- Reverse proxy: Nginx (recommended)

---

## Performance Monitoring

**Monitor these metrics:**

```bash
# Container resource usage
docker stats --no-stream

# Log file sizes
du -sh logs/

# Database size
du -sh data/qdrant_storage/

# Expected:
# - App: ~200-500 MB RAM
# - Qdrant: ~100-200 MB RAM
# - Ollama: ~2-4 GB RAM (with models loaded)
```

---

## Security Checklist

- [ ] `.env` file not committed to git
- [ ] Oracle credentials encrypted
- [ ] Port 8081 only accessible from internal network (use firewall)
- [ ] Qdrant storage permissions correct (1000:1000)
- [ ] Docker socket not exposed
- [ ] Container logs rotation enabled

---

## Migration Timeline

**Estimated Downtime:** 15-30 minutes

1. **T-10min**: Notify users, stop accepting new waves
2. **T-0min**: Stop old containers
3. **T+2min**: Pull code and images
4. **T+7min**: Build new image
5. **T+10min**: Start new containers
6. **T+12min**: Verify services
7. **T+15min**: Smoke tests
8. **T+20min**: Go live, notify users

---

## Success Criteria

Migration is successful when:

- ✅ All 3 containers running (app, qdrant, ollama)
- ✅ NiceGUI UI accessible on port 8081
- ✅ No errors in container logs
- ✅ Location conversion works
- ✅ Wave planning works
- ✅ AI assistant responds
- ✅ Oracle export works (if configured)

---

## Maintenance Commands

```bash
# View logs (live)
docker-compose logs -f app

# Restart specific container
docker-compose restart app

# Rebuild after code change
docker-compose build app && docker-compose restart app

# Clean up old images
docker image prune -a

# Backup Qdrant data
tar -czf qdrant-backup-$(date +%Y%m%d).tar.gz data/qdrant_storage/

# Check container health
docker inspect picker_optimization_app | grep -i health
```

---

## Contact & Support

**For issues:**
1. Check logs: `docker logs picker_optimization_app`
2. Review this document
3. Check GitHub issues: https://github.com/labeckimateusz/picker_optimization/issues
4. Contact: Tech Lead

---

**Version:** 1.0
**Last Updated:** 2025-12-31
**Validated On:** Local dev (Ubuntu 24.04, Docker 27.4.0)
**Next Steps:** Deploy to test server

---

## Appendix: Docker Compose Configuration

**Current Configuration:**

```yaml
services:
  app:
    build: .
    container_name: picker_optimization_app
    ports:
      - "8081:8080"  # External:Internal
    volumes:
      - ./src:/app/src
      - ./app:/app/app
      - ./config:/app/config
      - ./data:/app/data
      - ./cache:/app/cache
      - ./logs:/app/logs
    environment:
      - OLLAMA_HOST=http://ollama:11434
      - QDRANT_URL=http://qdrant:6333
    command: ["python", "-m", "uvicorn", "app.main:fastapi_app", "--host", "0.0.0.0", "--port", "8080", "--reload"]
    restart: unless-stopped

  qdrant:
    image: qdrant/qdrant:latest
    container_name: picker_qdrant
    ports:
      - "6333:6333"
    volumes:
      - ./data/qdrant_storage:/qdrant/storage
    restart: always

  ollama:
    image: ollama/ollama:latest
    container_name: picker_ollama
    ports:
      - "11435:11434"
    volumes:
      - ollama_models:/root/.ollama
    restart: unless-stopped
```

---

**End of Migration Procedure**
