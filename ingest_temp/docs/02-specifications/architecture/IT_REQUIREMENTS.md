# IT Infrastructure Requirements - Picker Optimization System

**Document for IT Department - Infrastructure Provisioning**

---

## 📋 Executive Summary

**Application Name:** Picker Optimization System (Liewood Wave Optimizer)
**Business Owner:** Mateusz Łabęcki
**GLPI Ticket:** 20749
**Purpose:** Warehouse picking route optimization
**Users:** Logwin Poland warehouse operations team
**Deployment:** Proxmox virtualization platform

---

## 🖥️ Server Requirements

### Minimum Specifications

| Resource | Minimum | Recommended | Notes |
|----------|---------|-------------|-------|
| **CPU** | 2 cores | 4 cores | x86_64 architecture |
| **RAM** | 4 GB | 8 GB | For optimization algorithms |
| **Storage** | 20 GB | 32 GB | SSD preferred |
| **Network** | 100 Mbps | 1 Gbps | Internal network access |
| **OS** | Ubuntu 24.04 LTS | Ubuntu 24.04 LTS | Server edition |

### Deployment Method

**Option A: Virtual Machine (Recommended)**
- Type: KVM VM on Proxmox
- Easier management and isolation
- Full OS control

**Option B: LXC Container**
- Type: Privileged LXC with Docker support
- Lighter weight
- Requires nested virtualization enabled

---

## 📦 Software Stack

### Operating System
- **OS:** Ubuntu 24.04 LTS Server
- **Kernel:** 6.8+ (default with Ubuntu 24.04)
- **Support:** Until April 2029 (5 years LTS)
- **Architecture:** x86_64 (AMD64)

### Container Runtime
- **Docker:** Version 24.0+ (latest stable)
- **Docker Compose:** Version 2.20+ (latest stable)
- **Installation:** Official Docker repository

### Application Components
- **Runtime:** Python 3.12.11 (containerized)
- **Web Framework:** Streamlit 1.50.0
- **Optimization Engine:** Google OR-Tools 9.14
- **Port:** 8501 (TCP)

---

## 🌐 Network Requirements

### Firewall Rules

**Inbound:**
| Port | Protocol | Source | Purpose |
|------|----------|--------|---------|
| 22 | TCP | Admin subnet | SSH management |
| 8501 | TCP | Internal network | Streamlit web interface |
| 80 | TCP | Internal network | HTTP (if reverse proxy used) |
| 443 | TCP | Internal network | HTTPS (if reverse proxy used) |

**Outbound:**
| Port | Protocol | Destination | Purpose |
|------|----------|-------------|---------|
| 443 | TCP | github.com | Git repository access |
| 1521 | TCP | Oracle DB server | Database queries (QPROD/QTEST3) |
| 80/443 | TCP | Internet | Package updates (apt, pip) |

### Network Configuration
- **IP Address:** Static IP recommended (e.g., 192.168.1.100)
- **Subnet:** Internal network
- **Gateway:** Internal gateway
- **DNS:** 8.8.8.8, 8.8.4.4 (or company DNS)
- **Hostname:** `picker-optimization` or `picker-opt-prod`

---

## 🔐 Security Requirements

### Access Control

**SSH Access:**
- SSH key authentication (password authentication disabled)
- Access limited to authorized administrators
- Default port: 22 (can be changed)

**Application Access:**
- Web interface on port 8501
- Access limited to internal network
- No public internet exposure required

### User Accounts

**System User:**
- Username: `logwin` (or per company standards)
- Groups: `docker`, `sudo`
- Home: `/home/logwin`
- Shell: `/bin/bash`

**Root Access:**
- Via `sudo` only
- Direct root login disabled

### Secrets Management

**Sensitive Data:**
- Oracle database credentials (in `.env` file)
- GitHub SSH keys (in `~/.ssh/`)
- Application secrets (in `.env` file)

**File Permissions:**
```
.env file: 600 (rw-------)
SSH keys: 600 (rw-------)
Application dir: 755 (rwxr-xr-x)
```

---

## 💾 Storage Requirements

### Disk Layout

```
/ (root)              - 15 GB  - System files
/home                 - 3 GB   - User data
/var/lib/docker       - 10 GB  - Docker images and containers
/opt or /apps         - 2 GB   - Application code
Swap                  - 2 GB   - Swap space
```

**Total:** 32 GB (recommended) or 20 GB (minimum)

### Storage Type
- **Preferred:** SSD (for better performance)
- **Acceptable:** HDD (for cost savings)
- **RAID:** Not required (data backed up via Git)

### Backup Strategy
- **Application Code:** GitHub repository (automatic)
- **Configuration:** Daily backup to network storage
- **Data Files:** Daily backup (if applicable)
- **VM Snapshots:** Before major updates
- **Retention:** 7 days rolling backup

---

## 🔗 External Dependencies

### Required Connectivity

**GitHub (required):**
- Host: `github.com`
- Protocol: SSH (port 22) and HTTPS (port 443)
- Purpose: Code repository access
- Frequency: On-demand (updates)

**Oracle Database (required):**
- Host: (your Oracle DB server)
- Port: 1521 (default TNS)
- Service: QPROD (production) or QTEST3 (testing)
- Protocol: Oracle TNS
- Purpose: Warehouse data queries
- Frequency: Real-time (per user request)

**Ubuntu Package Repositories (required):**
- Hosts: `archive.ubuntu.com`, `security.ubuntu.com`
- Protocol: HTTPS (port 443)
- Purpose: System updates
- Frequency: Weekly (automatic)

**Docker Hub (required during setup):**
- Host: `registry-1.docker.io`
- Protocol: HTTPS (port 443)
- Purpose: Base image download
- Frequency: During installation and updates

---

## 🏗️ Proxmox Configuration

### VM Creation Parameters

**If using VM (recommended):**

```yaml
VM Type: QEMU/KVM
VM ID: 200 (or available)
Name: picker-optimization

General:
  - Start at boot: Yes
  - Start/Shutdown order: 10

OS:
  - Type: Linux
  - Version: 6.x - 2.6 Kernel

System:
  - Machine: i440fx
  - BIOS: SeaBIOS (or OVMF for UEFI)
  - SCSI Controller: VirtIO SCSI single

Hard Disk:
  - Bus/Device: SCSI 0
  - Storage: (your storage pool)
  - Size: 32GB (recommended) or 20GB (minimum)
  - Cache: Write back
  - Discard: Yes (for SSD)

CPU:
  - Sockets: 1
  - Cores: 4 (recommended) or 2 (minimum)
  - Type: host (or kvm64)
  - Enable NUMA: No

Memory:
  - Memory (MiB): 8192 (recommended) or 4096 (minimum)
  - Minimum memory (MiB): 2048
  - Ballooning: Yes

Network:
  - Bridge: vmbr0 (or your bridge)
  - Model: VirtIO (paravirtualized)
  - VLAN Tag: (if applicable)
  - Firewall: Yes (if Proxmox firewall used)
```

### LXC Container Parameters

**If using LXC:**

```yaml
Container Type: LXC
CT ID: 300 (or available)
Hostname: picker-optimization

General:
  - Template: ubuntu-24.04-standard
  - Start at boot: Yes
  - Unprivileged container: No (Docker requires privileged)

Resources:
  - Cores: 4 (recommended) or 2 (minimum)
  - Memory (MiB): 8192 (recommended) or 4096 (minimum)
  - Swap (MiB): 512

Root Disk:
  - Storage: (your storage pool)
  - Size: 32GB (recommended) or 20GB (minimum)

Network:
  - Bridge: vmbr0
  - IPv4: Static (recommended) or DHCP
  - IPv4/CIDR: (your IP)/24
  - Gateway: (your gateway)

Features (IMPORTANT for Docker):
  - Nesting: Yes ✅
  - Keyctl: Yes ✅
```

**Manual config additions for LXC:**
Edit `/etc/pve/lxc/<CT_ID>.conf` and add:
```
lxc.apparmor.profile: unconfined
lxc.cgroup2.devices.allow: a
lxc.cap.drop:
lxc.mount.auto: proc:rw sys:rw
```

---

## 📋 Installation Procedure (for IT)

### Phase 1: VM/Container Provisioning (Proxmox Admin)

**Time:** 15 minutes

1. Download Ubuntu 24.04 LTS ISO or template
2. Create VM or LXC container with specifications above
3. Install Ubuntu (if VM) or start container (if LXC)
4. Configure networking (static IP recommended)
5. Provide access credentials to application owner

### Phase 2: System Configuration (Application Owner)

**Time:** 30 minutes

1. SSH into server
2. Update system packages
3. Install Docker and Docker Compose
4. Configure firewall (UFW)
5. Set up SSH keys for GitHub
6. Clone application repository
7. Configure environment variables
8. Build and start Docker container
9. Enable auto-start on boot
10. Verify application is running

**Detailed steps in:** `DEPLOYMENT.md`

---

## 📊 Performance Expectations

### Resource Utilization (Typical)

**Idle State:**
- CPU: <5%
- RAM: ~1.5 GB
- Disk I/O: Minimal
- Network: Minimal

**Active Use (1 user):**
- CPU: 10-30%
- RAM: ~2-3 GB
- Disk I/O: Low
- Network: <10 Mbps

**Peak Load (optimization running):**
- CPU: 50-100% (2-4 cores)
- RAM: ~4-6 GB
- Disk I/O: Moderate
- Network: <50 Mbps
- Duration: 5-30 seconds per optimization

### Concurrent Users
- **Expected:** 1-3 users
- **Maximum:** 5 users
- **Scaling:** Add more CPU cores if needed

---

## 🔄 Maintenance Windows

### Regular Maintenance

**Weekly:**
- System updates (automatic, outside business hours)
- Log rotation (automatic)

**Monthly:**
- Application updates (15 minutes, scheduled)
- Docker cleanup (5 minutes)
- Backup verification

**Quarterly:**
- Security patches (may require reboot)
- Performance review

### Downtime Requirements
- Planned maintenance: 1-2 hours per quarter
- Emergency fixes: As needed
- Updates without downtime: Most updates via Docker

---

## 🆘 Support & Escalation

### Responsibility Matrix

| Task | Owner | Contact |
|------|-------|---------|
| **Infrastructure (Proxmox, VM, Network)** | IT Department | (IT contact) |
| **OS Administration (Ubuntu)** | IT Department | (IT contact) |
| **Application Deployment** | Mateusz Łabęcki | (email/phone) |
| **Application Support** | Mateusz Łabęcki | (email/phone) |
| **Database Access** | Arkadiusz Sobczyk | (email/phone) |
| **End User Support** | Warehouse Team | (contact) |

### Escalation Path

1. **Application Issues** → Mateusz Łabęcki
2. **Infrastructure Issues** → IT Department
3. **Database Issues** → Arkadiusz Sobczyk
4. **Critical Issues** → GLPI Ticket 20749

---

## 📝 Deployment Checklist (for IT)

**Pre-Deployment:**
- [ ] Proxmox host has sufficient resources
- [ ] Network subnet and IP allocated
- [ ] Firewall rules documented
- [ ] Backup strategy approved
- [ ] Ubuntu 24.04 LTS template available
- [ ] Application owner notified

**Deployment:**
- [ ] VM/LXC created with correct specs
- [ ] Ubuntu installed and updated
- [ ] Static IP configured
- [ ] SSH access verified
- [ ] Credentials provided to application owner
- [ ] Firewall rules applied
- [ ] Documentation updated

**Post-Deployment:**
- [ ] Application running and accessible
- [ ] Auto-start configured
- [ ] Backups configured
- [ ] Monitoring configured (if applicable)
- [ ] Documentation updated with production details
- [ ] Handover completed
- [ ] GLPI ticket updated

---

## 📞 Contact Information

**Business Owner:**
- Name: Mateusz Łabęcki
- Email: (your email)
- Phone: (your phone)
- GLPI Ticket: 20749

**Technical Contact:**
- Name: Mateusz Łabęcki (Application)
- Name: Arkadiusz Sobczyk (Database)

**Repository:**
- GitHub: https://github.com/labeckimateusz/picker_optimization (Private)
- Documentation: See `DEPLOYMENT.md` for detailed steps

---

## 📄 Additional Documents

- **DEPLOYMENT.md** - Complete deployment guide with commands
- **GIT_WORKFLOW.md** - Git and GitHub workflow
- **README.md** - Application overview and architecture
- **docker-compose.yml** - Docker configuration
- **Dockerfile** - Container definition

---

## ✅ Approval

**Requested By:** Mateusz Łabęcki
**Date:** 2025-10-31
**Priority:** Medium
**Target Deployment:** (to be scheduled)

**IT Department Approval:**
- [ ] Resource allocation approved
- [ ] Network configuration approved
- [ ] Security requirements reviewed
- [ ] Backup strategy approved
- [ ] Deployment scheduled

**Approved By:** ___________________
**Date:** ___________________
**Scheduled Deployment:** ___________________

---

**Document Version:** 1.0
**Last Updated:** 2025-10-31
**Status:** Ready for IT Review
