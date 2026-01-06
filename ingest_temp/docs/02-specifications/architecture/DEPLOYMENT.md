# Production Deployment Guide - Proxmox + Ubuntu 24.04 LTS

Complete guide for deploying Picker Optimization to production environment.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Method 1: VM Deployment (Recommended)](#method-1-vm-deployment-recommended)
- [Method 2: LXC Container Deployment](#method-2-lxc-container-deployment)
- [Post-Deployment Configuration](#post-deployment-configuration)
- [Maintenance & Updates](#maintenance--updates)
- [Monitoring & Troubleshooting](#monitoring--troubleshooting)
- [Backup & Recovery](#backup--recovery)

---

## 🎯 Overview

This application will run as a Docker container inside either:
- **Ubuntu 24.04 LTS VM** (recommended for full compatibility)
- **Ubuntu 24.04 LTS LXC container** (lighter weight)

**Architecture:**
```
Proxmox Host
  └─> Ubuntu 24.04 LTS VM/LXC
      └─> Docker Container (picker_optimization)
          └─> NiceGUI/FastAPI App (port 8080)
```

---

## ✅ Prerequisites

### On Proxmox Host

- Proxmox VE 8.0+
- At least 4GB free RAM
- 20GB free storage
- Network connectivity

### Required Access

- SSH access to Proxmox host
- Ubuntu 24.04 LTS ISO (for VM) or template (for LXC)
- GitHub access (for cloning repository)

---

## 🖥️ Method 1: VM Deployment (Recommended)

### Step 1: Create Ubuntu 24.04 LTS VM on Proxmox

**Via Proxmox Web UI:**

1. **Download Ubuntu 24.04 LTS ISO** (if not already available)
   - Go to: Datacenter → Storage → local → ISO Images
   - Download from: https://releases.ubuntu.com/24.04/ubuntu-24.04-live-server-amd64.iso

2. **Create VM:**
   - Click "Create VM"
   - **General:**
     - Node: (select your node)
     - VM ID: (e.g., 200)
     - Name: `picker-optimization`
   - **OS:**
     - ISO: Ubuntu 24.04 LTS
   - **System:**
     - Machine: Default (i440fx)
     - BIOS: Default (SeaBIOS)
     - SCSI Controller: VirtIO SCSI
   - **Disks:**
     - Size: 20GB (minimum, 32GB recommended)
     - Storage: (your storage)
   - **CPU:**
     - Cores: 2 (minimum, 4 recommended)
     - Type: host
   - **Memory:**
     - RAM: 4096MB (4GB minimum, 8GB recommended)
   - **Network:**
     - Bridge: vmbr0
     - Model: VirtIO

3. **Start VM and Install Ubuntu:**
   - Start the VM
   - Follow Ubuntu installation wizard:
     - Language: English
     - Keyboard: (your layout)
     - Network: DHCP (or static IP if preferred)
     - Storage: Use entire disk
     - Profile setup:
       - Your name: `logwin`
       - Server name: `picker-optimization`
       - Username: `logwin`
       - Password: (secure password)
     - SSH: Install OpenSSH server ✅
     - Featured snaps: None (skip)
   - Reboot after installation

4. **Note the IP address:**
   ```bash
   # After reboot, login and check IP
   ip addr show
   # Note the IP address (e.g., 192.168.1.100)
   ```

### Step 2: Initial Server Setup

**SSH into the VM:**
```bash
ssh logwin@192.168.1.100
```

**Update system:**
```bash
sudo apt update
sudo apt upgrade -y
sudo reboot
```

**Reconnect after reboot:**
```bash
ssh logwin@192.168.1.100
```

### Step 3: Install Docker

```bash
# Install Docker using official script
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add user to docker group
sudo usermod -aG docker $USER

# Install Docker Compose
sudo apt install docker-compose -y

# Logout and login again for group changes
exit
ssh logwin@192.168.1.100

# Verify installation
docker --version
docker-compose --version
```

### Step 4: Install Git and Configure SSH

```bash
# Install Git
sudo apt install git -y

# Generate SSH key for GitHub
ssh-keygen -t ed25519 -C "picker-optimization-production" -f ~/.ssh/id_ed25519 -N ""

# Display public key
cat ~/.ssh/id_ed25519.pub
```

**Add this SSH key to GitHub:**
1. Copy the displayed public key
2. Go to: https://github.com/settings/keys
3. Click "New SSH key"
4. Title: `Proxmox Production Server`
5. Paste key and save

**Test connection:**
```bash
ssh-keyscan github.com >> ~/.ssh/known_hosts
ssh -T git@github.com
# Should see: "Hi labeckimateusz! You've successfully authenticated..."
```

### Step 5: Clone Repository

```bash
# Create application directory
mkdir -p ~/apps
cd ~/apps

# Clone repository
git clone git@github.com:labeckimateusz/picker_optimization.git
cd picker_optimization

# Verify files
ls -la
```

### Step 6: Configure Environment

```bash
# Create .env file
cp .env.example .env
nano .env
```

**Example .env content:**
```bash
# Oracle Database Configuration
ORACLE_HOST=your-oracle-host
ORACLE_PORT=1521
ORACLE_SERVICE=QPROD
ORACLE_USER=your-username
ORACLE_PASSWORD=your-password

# Streamlit Configuration
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0
```

Save and exit (Ctrl+X, Y, Enter)

### Step 7: Build and Start Application

```bash
# Go back to project root
cd ~/apps/picker_optimization

# Build Docker image
./docker-helper.sh build

# Start application
./docker-helper.sh start

# Check logs
./docker-helper.sh logs
```

### Step 8: Configure Firewall (Optional but Recommended)

```bash
# Install UFW firewall
sudo apt install ufw -y

# Allow SSH
sudo ufw allow 22/tcp

# Allow NiceGUI
sudo ufw allow 8080/tcp

# Enable firewall
sudo ufw enable

# Check status
sudo ufw status
```

### Step 9: Test Application

**From another machine on the network:**
```bash
# Replace with your VM's IP
curl http://192.168.1.100:8080
```

**In browser:**
```
http://192.168.1.100:8080
```

You should see the NiceGUI application!

### Step 10: Configure Auto-Start (Systemd)

Create systemd service to auto-start on boot:

```bash
sudo nano /etc/systemd/system/picker-optimization.service
```

**Service file content:**
```ini
[Unit]
Description=Picker Optimization Docker Container
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/logwin/apps/picker_optimization
ExecStart=/usr/bin/docker-compose up -d
ExecStop=/usr/bin/docker-compose down
User=logwin
Group=logwin

[Install]
WantedBy=multi-user.target
```

**Enable and start service:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable picker-optimization.service
sudo systemctl start picker-optimization.service

# Check status
sudo systemctl status picker-optimization.service

# Test by rebooting
sudo reboot
```

After reboot, application should start automatically.

---

## 📦 Method 2: LXC Container Deployment

### Step 1: Create Ubuntu 24.04 LXC Container

**Via Proxmox Web UI:**

1. **Download Ubuntu 24.04 template** (if not available):
   ```bash
   # On Proxmox host
   pveam update
   pveam available | grep ubuntu
   pveam download local ubuntu-24.04-standard_24.04-2_amd64.tar.zst
   ```

2. **Create LXC Container:**
   - Click "Create CT"
   - **General:**
     - CT ID: (e.g., 300)
     - Hostname: `picker-optimization`
     - Password: (secure password)
   - **Template:**
     - Storage: local
     - Template: ubuntu-24.04-standard
   - **Root Disk:**
     - Size: 16GB
   - **CPU:**
     - Cores: 2
   - **Memory:**
     - RAM: 4096MB
     - Swap: 512MB
   - **Network:**
     - Bridge: vmbr0
     - IPv4: DHCP (or static)
   - **Options:**
     - Start at boot: ✅
     - **IMPORTANT:** Features → Nesting: ✅ (required for Docker)
     - **IMPORTANT:** Features → Keyctl: ✅ (required for Docker)

3. **Start container**

### Step 2: Configure LXC for Docker Support

**On Proxmox host, edit container config:**
```bash
# Replace 300 with your CT ID
nano /etc/pve/lxc/300.conf
```

**Add these lines:**
```
lxc.apparmor.profile: unconfined
lxc.cgroup2.devices.allow: a
lxc.cap.drop:
lxc.mount.auto: proc:rw sys:rw
```

**Restart container:**
```bash
pct stop 300
pct start 300
```

### Step 3: Enter Container and Setup

```bash
# On Proxmox host
pct enter 300
```

**Inside container, follow same steps as VM:**
- Update system
- Install Docker (Step 3 from VM method)
- Install Git and SSH (Step 4 from VM method)
- Clone repository (Step 5 from VM method)
- Configure and run (Steps 6-9 from VM method)

**Note:** LXC doesn't use systemd the same way, so auto-start is handled by Proxmox's "Start at boot" option.

---

## ⚙️ Post-Deployment Configuration

### Set Static IP (Recommended for Production)

**Edit netplan:**
```bash
sudo nano /etc/netplan/00-installer-config.yaml
```

**Example static IP config:**
```yaml
network:
  version: 2
  ethernets:
    ens18:  # or your interface name
      dhcp4: no
      addresses:
        - 192.168.1.100/24
      gateway4: 192.168.1.1
      nameservers:
        addresses:
          - 8.8.8.8
          - 8.8.4.4
```

**Apply:**
```bash
sudo netplan apply
```

### Configure Reverse Proxy (Optional - Nginx)

If you want HTTPS or custom domain:

```bash
sudo apt install nginx -y

sudo nano /etc/nginx/sites-available/picker-optimization
```

**Nginx config:**
```nginx
server {
    listen 80;
    server_name picker.yourcompany.com;

    location / {
        proxy_pass http://localhost:8080;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

**Enable:**
```bash
sudo ln -s /etc/nginx/sites-available/picker-optimization /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
sudo ufw allow 80/tcp
```

---

## 🔄 Maintenance & Updates

### Update Application Code

```bash
cd ~/apps/picker_optimization

# Pull latest changes
git pull origin develop

# Rebuild and restart
./docker-helper.sh rebuild
```

### Update Docker Image

```bash
cd ~/apps/picker_optimization

# Pull latest base image
docker pull python:3.12.11-slim

# Rebuild
./docker-helper.sh rebuild
```

### Update System Packages

```bash
sudo apt update
sudo apt upgrade -y
sudo reboot  # If kernel updated
```

### View Application Logs

```bash
cd ~/apps/picker_optimization
./docker-helper.sh logs

# Or follow logs in real-time
docker-compose logs -f --tail=100
```

---

## 📊 Monitoring & Troubleshooting

### Check Application Status

```bash
# Docker container status
docker ps

# Application logs
cd ~/apps/picker_optimization
./docker-helper.sh logs

# System resources
htop
df -h
free -h
```

### Common Issues

**Issue: Container won't start**
```bash
# Check Docker logs
docker-compose logs

# Check if port 8080 is already in use
sudo netstat -tlnp | grep 8080

# Restart Docker service
sudo systemctl restart docker
```

**Issue: Can't connect to application**
```bash
# Check if container is running
docker ps

# Check firewall
sudo ufw status

# Test locally
curl http://localhost:8080
```

**Issue: Out of disk space**
```bash
# Clean old Docker images
docker system prune -a

# Check disk usage
df -h
du -sh ~/apps/picker_optimization/*
```

### Performance Monitoring

**Install monitoring tools:**
```bash
sudo apt install htop iotop nethogs -y

# CPU/Memory
htop

# Disk I/O
sudo iotop

# Network
sudo nethogs
```

---

## 💾 Backup & Recovery

### Backup Strategy

**1. Application Code (Git handles this):**
```bash
# Code is in GitHub, just pull latest
git pull origin develop
```

**2. Configuration Files:**
```bash
# Backup .env and other configs
cd ~/apps/picker_optimization
tar -czf ~/backup-config-$(date +%Y%m%d).tar.gz \
    .env \
    docker-compose.yml \
    Dockerfile
```

**3. Data Files (if any):**
```bash
# Backup data directory
cd ~/apps/picker_optimization
tar -czf ~/backup-data-$(date +%Y%m%d).tar.gz \
    data/
```

**4. VM/LXC Snapshot (Proxmox):**
```bash
# On Proxmox host - create snapshot
# For VM (ID 200)
qm snapshot 200 backup-before-update

# For LXC (ID 300)
pct snapshot 300 backup-before-update

# List snapshots
qm listsnapshot 200
pct listsnapshot 300

# Restore snapshot if needed
qm rollback 200 backup-before-update
pct rollback 300 backup-before-update
```

### Automated Backups

**Create backup script:**
```bash
nano ~/backup-picker.sh
```

**Script content:**
```bash
#!/bin/bash
BACKUP_DIR=~/backups
DATE=$(date +%Y%m%d_%H%M%S)
APP_DIR=~/apps/picker_optimization

mkdir -p $BACKUP_DIR

# Backup configs
tar -czf $BACKUP_DIR/config-$DATE.tar.gz \
    $APP_DIR/.env \
    $APP_DIR/docker-compose.yml \
    $APP_DIR/Dockerfile

# Backup data (if exists)
if [ -d "$APP_DIR/data" ]; then
    tar -czf $BACKUP_DIR/data-$DATE.tar.gz \
        $APP_DIR/data
fi

# Keep only last 7 backups
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
```

**Make executable and schedule:**
```bash
chmod +x ~/backup-picker.sh

# Add to crontab (daily at 2 AM)
crontab -e

# Add this line:
0 2 * * * /home/logwin/backup-picker.sh >> /home/logwin/backup.log 2>&1
```

### Disaster Recovery

**Complete restore procedure:**

1. **Create new VM/LXC** (follow deployment steps)

2. **Restore from backup:**
```bash
cd ~/apps/picker_optimization

# Restore configs
tar -xzf ~/backup-config-YYYYMMDD.tar.gz -C ~/apps/picker_optimization

# Restore data
tar -xzf ~/backup-data-YYYYMMDD.tar.gz -C ~/apps/picker_optimization

# Or just pull from GitHub
git pull origin develop
```

3. **Start application:**
```bash
./docker-helper.sh start
```

---

## 📝 Production Checklist

Before going live:

- [ ] Static IP configured
- [ ] Firewall configured (UFW)
- [ ] Auto-start on boot enabled (systemd)
- [ ] Backups configured (automated)
- [ ] Monitoring set up
- [ ] .env file configured with production credentials
- [ ] SSH key authentication working
- [ ] Application accessible from network
- [ ] Logs reviewed for errors
- [ ] Performance tested with expected load
- [ ] Reverse proxy configured (if needed)
- [ ] SSL/TLS configured (if needed)
- [ ] Documentation updated with production IP/hostname

---

## 🆘 Support

### Quick Commands Reference

```bash
# Application management
cd ~/apps/picker_optimization
./docker-helper.sh start     # Start
./docker-helper.sh stop      # Stop
./docker-helper.sh restart   # Restart
./docker-helper.sh logs      # View logs
./docker-helper.sh shell     # Open shell in container

# System management
sudo systemctl status picker-optimization  # Service status
sudo systemctl restart picker-optimization # Restart service
docker ps                                  # Container status
docker stats                               # Resource usage

# Updates
cd ~/apps/picker_optimization
git pull origin develop
./docker-helper.sh rebuild

# Logs
./docker-helper.sh logs
journalctl -u picker-optimization -f

# Cleanup
docker system prune -a
```

### Contact

- **System Admin**: (your contact)
- **Developer**: Mateusz Łabęcki
- **GLPI Ticket**: 20749
- **GitHub**: https://github.com/labeckimateusz/picker_optimization

---

## 📝 Changelog

### 2025-12-09: Docker Configuration Fixed
- ✅ Fixed Dockerfile to copy all required files (config/, scripts/)
- ✅ Fixed docker-compose.yml to mount config/ volume (CRITICAL)
- ✅ Added .dockerignore for optimized builds
- ✅ Added docker-init.sh for distance matrix initialization
- ✅ Updated to support both Admin UI (8501) and User UI (8502)
- ✅ Changed default command to admin_ui.py (was user_ui.py)

### Known Issues (2025-12-09)
- ⚠️ Distance matrix must be built after first container start
  - Run: `docker-compose exec admin python scripts/docker-init.sh`
  - Or uncomment line 43 in Dockerfile to pre-build (increases build time)
- ⚠️ Windows 11 compatibility not yet tested
- ⚠️ User UI (port 8502) is commented out by default in docker-compose.yml

---

**Document Version:** 1.1
**Last Updated:** 2025-12-09
**Tested On:** Proxmox 8.0 + Ubuntu 24.04 LTS + Linux (dev environment)
