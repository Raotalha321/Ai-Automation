# 🚀 Deploying to Hostinger VPS

## Prerequisites Check

Your Hostinger VPS needs:
- **OS**: Ubuntu 20.04 or newer
- **RAM**: Minimum 4GB (8GB recommended for Android emulator)
- **CPU**: 2+ cores
- **Storage**: 20GB+ free space
- **Root/sudo access**

---

## Step 1: Connect to Your VPS

### From Windows (PowerShell or CMD):
```bash
ssh root@your-vps-ip
```

Or use the **Web Terminal** in Hostinger panel (Browser SSH).

---

## Step 2: Install Required Software

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.24.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Install Python & pip
sudo apt install -y python3 python3-pip python3-venv

# Verify installations
docker --version
docker-compose --version
python3 --version
```

---

## Step 3: Upload Your Project

### Option A: Using Git (Recommended)
```bash
# Create deployment directory
mkdir -p /var/www/ai-platform
cd /var/www/ai-platform

# Clone or initialize git
git init
# Then push from your local machine
```

### Option B: Using SCP from Your Windows Machine
```powershell
# From your project directory
scp -r * root@your-vps-ip:/var/www/ai-platform/
```

### Option C: Manual Upload via Hostinger File Manager
1. Go to Hostinger panel → File Manager
2. Create folder `/var/www/ai-platform`
3. Upload all project files

---

## Step 4: Setup Backend Dependencies

```bash
cd /var/www/ai-platform/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## Step 5: Configure Environment

```bash
cd /var/www/ai-platform

# Create .env file
cp .env.example .env

# Edit if needed
nano .env
```

---

## Step 6: Enable KVM for Android Emulator (IMPORTANT!)

The Android emulator needs KVM for hardware acceleration:

```bash
# Check if KVM is available
egrep -c '(vmx|svm)' /proc/cpuinfo
# If returns > 0, KVM is available

# Install KVM
sudo apt install -y qemu-kvm libvirt-daemon-system libvirt-clients bridge-utils

# Add user to kvm group
sudo usermod -aG kvm $USER
sudo usermod -aG docker $USER

# Reboot (important!)
sudo reboot
```

**⚠️ NOTE**: Some VPS providers don't support nested virtualization. If KVM doesn't work:
- **Option 1**: Use a physical Android device connected via ADB
- **Option 2**: Use cloud device farm (AWS Device Farm, BrowserStack, etc.)
- **Option 3**: Switch to x86 emulator without hardware acceleration (slower)

---

## Step 7: Start Docker Services

```bash
cd /var/www/ai-platform

# Start Docker containers
docker-compose up -d

# Check status
docker-compose ps

# Wait 3-5 minutes for Android to boot
docker logs -f android-emulator

# You should see: "Emulator is ready"
```

---

## Step 8: Start Flask Backend with Supervisor (Production)

### Install Supervisor
```bash
sudo apt install -y supervisor
```

### Create Supervisor Config
```bash
sudo nano /etc/supervisor/conf.d/ai-platform.conf
```

**Paste this config:**
```ini
[program:ai-platform]
directory=/var/www/ai-platform/backend
command=/var/www/ai-platform/backend/venv/bin/python app.py
user=root
autostart=true
autorestart=true
stopasgroup=true
killasgroup=true
stderr_logfile=/var/log/ai-platform.err.log
stdout_logfile=/var/log/ai-platform.out.log
environment=FLASK_ENV=production
```

### Start the service
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start ai-platform

# Check status
sudo supervisorctl status ai-platform
```

---

## Step 9: Setup Nginx Reverse Proxy

```bash
# Install Nginx
sudo apt install -y nginx

# Create site config
sudo nano /etc/nginx/sites-available/ai-platform
```

**Paste this config:**
```nginx
server {
    listen 80;
    server_name your-vps-ip;  # Replace with your domain or IP

    # Main Flask app
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support for real-time updates
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # noVNC (Android screen viewer)
    location /vnc {
        proxy_pass http://127.0.0.1:6080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # Optional: Serve videos directly
    location /videos {
        alias /var/www/ai-platform/videos;
        autoindex on;
    }
}
```

### Enable site and restart Nginx
```bash
sudo ln -s /etc/nginx/sites-available/ai-platform /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## Step 10: Configure Firewall

```bash
# Allow SSH, HTTP, HTTPS
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Enable firewall
sudo ufw enable
sudo ufw status
```

---

## Step 11: Setup SSL (Optional but Recommended)

If you have a domain name:

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal is setup automatically
```

---

## Step 12: Access Your Platform

### Your platform will be available at:
- **Main App**: `http://your-vps-ip`
- **Live Android Screen**: `http://your-vps-ip/vnc`
- **Test Videos**: `http://your-vps-ip/videos`

With SSL/domain:
- **Main App**: `https://your-domain.com`
- **Live Android Screen**: `https://your-domain.com/vnc`

---

## 📊 Monitoring & Maintenance

### Check Docker containers
```bash
docker-compose ps
docker-compose logs -f
```

### Check Flask backend
```bash
sudo supervisorctl status ai-platform
sudo tail -f /var/log/ai-platform.out.log
```

### Check Nginx
```bash
sudo systemctl status nginx
sudo tail -f /var/log/nginx/access.log
```

### Restart services
```bash
# Restart Docker
docker-compose restart

# Restart Flask
sudo supervisorctl restart ai-platform

# Restart Nginx
sudo systemctl restart nginx
```

### View Android emulator
```bash
# Access noVNC in browser
http://your-vps-ip:6080

# Or connect via ADB
adb connect your-vps-ip:5555
```

---

## 🔧 Troubleshooting

### Android emulator not starting
```bash
# Check logs
docker logs android-emulator

# Common issues:
# 1. Not enough RAM (need 4GB+)
# 2. KVM not enabled
# 3. Nested virtualization not supported by VPS
```

### Flask app not responding
```bash
# Check if running
sudo supervisorctl status ai-platform

# View logs
sudo tail -100 /var/log/ai-platform.err.log

# Restart
sudo supervisorctl restart ai-platform
```

### Can't access via browser
```bash
# Check Nginx
sudo systemctl status nginx

# Test ports
sudo netstat -tulpn | grep :80
sudo netstat -tulpn | grep :5000

# Check firewall
sudo ufw status
```

---

## 🎯 Performance Optimization

### For production use:

1. **Enable PostgreSQL** (uncomment in docker-compose.yml)
2. **Add Redis** for caching
3. **Use Gunicorn** instead of Flask dev server
4. **Setup log rotation**
5. **Configure auto-backups**
6. **Monitor resource usage**

---

## 🔐 Security Checklist

- ✅ Use SSH keys instead of passwords
- ✅ Disable root SSH login
- ✅ Enable firewall (UFW)
- ✅ Setup SSL certificate
- ✅ Regular security updates
- ✅ Limit Docker ports exposure
- ✅ Use environment variables for secrets
- ✅ Setup fail2ban for brute force protection

---

## 📱 Alternative: If KVM Doesn't Work

### Option 1: Use BrowserStack/Sauce Labs
```python
# Modify backend to connect to cloud devices
# BrowserStack Appium endpoint
```

### Option 2: Use Physical Device
```bash
# Connect Android device via USB
# Enable USB over IP
```

### Option 3: ARM-based VPS
- Use providers like Oracle Cloud (ARM instances support Android)
- AWS Graviton instances

---

## 💰 Estimated Resource Usage

| Component | RAM | CPU | Storage |
|-----------|-----|-----|---------|
| Android Emulator | 2-3GB | 1-2 cores | 5GB |
| Flask Backend | 256MB | 0.5 core | 100MB |
| PostgreSQL | 512MB | 0.5 core | 1GB |
| Nginx | 128MB | 0.1 core | 50MB |
| **Total** | **~4GB** | **2-3 cores** | **~7GB** |

---

## 📞 Quick Commands Reference

```bash
# SSH to VPS
ssh root@your-vps-ip

# Check all services
docker-compose ps
sudo supervisorctl status
sudo systemctl status nginx

# View logs
docker-compose logs -f android-emulator
sudo tail -f /var/log/ai-platform.out.log
sudo tail -f /var/log/nginx/access.log

# Restart everything
docker-compose restart
sudo supervisorctl restart ai-platform
sudo systemctl restart nginx

# Update code
cd /var/www/ai-platform
git pull
sudo supervisorctl restart ai-platform
docker-compose restart
```

---

**🎉 Your AI Test Platform is now live on Hostinger VPS!**
