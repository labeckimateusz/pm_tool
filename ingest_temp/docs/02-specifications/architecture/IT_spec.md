## Specyfikacja Wdrożenia Środowiska: Aplikacja "Picker Optimization"

**Data:** 2025-10-12
**Główni deweloperzy:** Mateusz Łabęcki (Główny Architekt), Arkadiusz Sobczyk (Oracle SQL, Specyfikacje ERP)
**Zespół IT:** Szymon, Łukasz
**Wersja:** 3.0

---

## 1. Cel Dokumentu

Dokument ten jest szczegółową instrukcją dla działu IT (Szymon, Łukasz) w celu przygotowania środowiska serwerowego (**TEST** i **PROD**) dla aplikacji `Picker Optimization`. Ze względu na specyfikę projektu, instrukcje są maksymalnie precyzyjne i przeznaczone do wykonania krok po kroku.

---

## 2. Architektura Rozwiązania

### 2.1. Ogólna Architektura

*   **Host:** Serwer Proxmox.
*   **Gość:** **Dwie** dedykowane maszyny wirtualne (VM):
    *   **VM TEST** - środowisko testowe
    *   **VM PROD** - środowisko produkcyjne
*   **Przyspieszenie Obliczeń:** VM będą wyposażone w kartę graficzną (GPU) NVIDIA w celu akceleracji obliczeń związanych z modelami językowymi (LLM).
*   **Izolacja Środowiska:** Używamy `Conda` do zarządzania środowiskiem Python i jego zależnościami.

### 2.2. Przepływ Danych

```
Oracle DB (Logwin)
    ↓
Eksport danych do CSV (przez Arkadiusza/IT)
    ↓
┌──────────────────────────────────────────┐
│  Serwer Plików (NFS/SMB)                 │
│  ├── /exports/picker_test/input/         │  ← Dane dla TEST
│  ├── /exports/picker_test/output/        │  ← Wyniki z TEST
│  ├── /exports/picker_prod/input/         │  ← Dane dla PROD
│  └── /exports/picker_prod/output/        │  ← Wyniki z PROD
└──────────────────────────────────────────┘
    ↓                           ↓
┌──────────────┐         ┌──────────────┐
│   VM TEST    │         │   VM PROD    │
│ /data/input  │         │ /data/input  │
│ /data/output │         │ /data/output │
└──────────────┘         └──────────────┘
```

**Kluczowe zasady separacji:**
- ✅ Każde środowisko (TEST/PROD) ma **oddzielne foldery** na serwerze plików
- ✅ Dane testowe **nigdy** nie mieszają się z danymi produkcyjnymi
- ✅ Wyniki z TEST i PROD są **całkowicie oddzielne**

---

## 3. Krok 1: Przygotowanie Maszyn Wirtualnych (VM) w Proxmox

**Zadanie dla: Dział IT (Szymon, Łukasz)**

Proszę o przygotowanie **dwóch identycznych VM** o następujących parametrach:

### 3.1. Nazewnictwo VM

| Środowisko | Nazwa VM w Proxmox | Hostname | IP (przykład) |
|------------|-------------------|----------|---------------|
| TEST | `picker-optimization-test` | `picker-test` | 10.x.x.101 |
| PROD | `picker-optimization-prod` | `picker-prod` | 10.x.x.102 |

### 3.2. Specyfikacja VM (identyczna dla obu)

*   **System operacyjny:** **Ubuntu Server 22.04 LTS**
*   **Zasoby:**
    *   **vCPU:** 8 rdzeni
    *   **RAM:** 16 GB (minimum, 32 GB zalecane ze względu na LLM)
    *   **Dysk Systemowy:** 100 GB SSD
    *   **Dysk na Dane:** 200 GB SSD (na dane, modele AI, logi)
*   **Karta Graficzna (GPU):**
    *   Proszę o skonfigurowanie **PCI Passthrough** w Proxmox w celu przekazania fizycznej karty NVIDIA bezpośrednio do maszyny wirtualnej.
    *   **Uwaga:** Jeśli mamy tylko jedną kartę GPU, można ją przypisać tylko do jednej VM (priorytet: **PROD**). VM TEST może działać bez GPU (wolniej, ale funkcjonalnie).
    *   Jest to kluczowy i potencjalnie skomplikowany krok. Proszę postępować zgodnie z oficjalną dokumentacją Proxmox: [PCI Passthrough - Proxmox VE](https://pve.proxmox.com/wiki/PCI_Passthrough).
    *   W razie problemów będziemy to konfigurować wspólnie.

---

## 4. Krok 2: Podstawowa Konfiguracja Systemu na VM

**Zadanie dla: Dział IT (Szymon, Łukasz)**

**Uwaga:** Poniższe kroki należy wykonać **na obu VM** (TEST i PROD).

Po zalogowaniu się do nowej VM jako root, proszę wykonać poniższe komendy.

### 4.1. Aktualizacja systemu

```bash
apt update && apt upgrade -y
```

### 4.2. Instalacja podstawowych narzędzi

```bash
apt install -y wget git nfs-common cifs-utils build-essential ufw htop
```

### 4.3. Stworzenie użytkownika aplikacji

```bash
adduser picker_app
# Opcjonalnie, jeśli potrzebny dostęp sudo:
# usermod -aG sudo picker_app
```

### 4.4. Stworzenie struktury katalogów

```bash
# Katalogi aplikacji
mkdir -p /app/picker_optimization

# Katalogi danych - WAŻNE: oddzielne foldery input/output
mkdir -p /data/input     # Tutaj będą montowane dane wejściowe z serwera plików
mkdir -p /data/output    # Tutaj aplikacja zapisuje wyniki

# Katalog na logi
mkdir -p /var/log/picker_app

# Ustawienie właściciela
chown -R picker_app:picker_app /app
chown -R picker_app:picker_app /data
chown -R picker_app:picker_app /var/log/picker_app
```

### 4.5. Konfiguracja Firewall (UFW)

```bash
# Włączenie firewall
ufw enable

# Port dla SSH (standardowo)
ufw allow 22/tcp

# Port dla Streamlit
ufw allow 8501/tcp

# Dostęp wychodzący (HTTP/HTTPS) - domyślnie dozwolony
ufw status
```

**Uwaga dla IT:** Proszę o dodatkową konfigurację firewall na poziomie sieci, aby:
- Port **8501** na VM TEST był dostępny tylko z sieci wewnętrznej
- Port **8501** na VM PROD był dostępny tylko z sieci wewnętrznej (ewentualnie przez VPN)

---

## 5. Krok 2.5: Montowanie Udostępnionych Folderów (NFS/SMB)

**Zadanie dla: Dział IT (Szymon, Łukasz) + Arkadiusz Sobczyk**

### 5.1. Przygotowanie Serwera Plików

**Zadanie dla Arkadiusz/IT:** Proszę o stworzenie następujących folderów na serwerze plików:

```
/exports/picker_test/input/     # Dane wejściowe dla TEST
/exports/picker_test/output/    # Wyniki z TEST
/exports/picker_prod/input/     # Dane wejściowe dla PROD
/exports/picker_prod/output/    # Wyniki z PROD
```

Eksport danych z Oracle do CSV powinien trafiać:
- Do folderu `picker_test/input/` dla testów
- Do folderu `picker_prod/input/` dla produkcji

### 5.2. Montowanie przez NFS (Preferowane)

**Na VM TEST:**

```bash
# Dodaj do /etc/fstab:
echo "[IP_SERWERA_NFS]:/exports/picker_test/input /data/input nfs defaults,_netdev 0 0" >> /etc/fstab
echo "[IP_SERWERA_NFS]:/exports/picker_test/output /data/output nfs defaults,_netdev 0 0" >> /etc/fstab

# Zamontuj
mount -a

# Weryfikacja
df -h | grep /data
```

**Na VM PROD:**

```bash
# Dodaj do /etc/fstab:
echo "[IP_SERWERA_NFS]:/exports/picker_prod/input /data/input nfs defaults,_netdev 0 0" >> /etc/fstab
echo "[IP_SERWERA_NFS]:/exports/picker_prod/output /data/output nfs defaults,_netdev 0 0" >> /etc/fstab

# Zamontuj
mount -a

# Weryfikacja
df -h | grep /data
```

### 5.3. Montowanie przez SMB/CIFS (Alternatywa)

Jeśli używamy Windows Share zamiast NFS:

**Na obu VM:**

```bash
# Stwórz plik z poświadczeniami
nano /etc/.smbcredentials
# Zawartość:
username=[USER]
password=[HASŁO]

chmod 600 /etc/.smbcredentials
```

**Na VM TEST:**

```bash
# Dodaj do /etc/fstab:
echo "//[IP_SERWERA]/picker_test_input /data/input cifs credentials=/etc/.smbcredentials,uid=picker_app,gid=picker_app 0 0" >> /etc/fstab
echo "//[IP_SERWERA]/picker_test_output /data/output cifs credentials=/etc/.smbcredentials,uid=picker_app,gid=picker_app 0 0" >> /etc/fstab

# Zamontuj
mount -a
```

**Na VM PROD:**

```bash
# Dodaj do /etc/fstab:
echo "//[IP_SERWERA]/picker_prod_input /data/input cifs credentials=/etc/.smbcredentials,uid=picker_app,gid=picker_app 0 0" >> /etc/fstab
echo "//[IP_SERWERA]/picker_prod_output /data/output cifs credentials=/etc/.smbcredentials,uid=picker_app,gid=picker_app 0 0" >> /etc/fstab

# Zamontuj
mount -a
```

### 5.4. Weryfikacja Montowania

**Na obu VM:**

```bash
# Sprawdź czy foldery są zamontowane
df -h | grep /data
mount | grep /data

# Sprawdź uprawnienia
ls -la /data/
ls -la /data/input
ls -la /data/output

# Test zapisu (jako picker_app)
su - picker_app
touch /data/output/test_write.txt
rm /data/output/test_write.txt
```

---

## 6. Krok 3: Instalacja Sterowników GPU i Conda

**Zadanie dla: Dział IT (Szymon, Łukasz)**

**Uwaga:** Kroki GPU wykonaj **tylko na VM z przypisaną kartą** (prawdopodobnie PROD). Conda zainstaluj na **obu VM**.

### 6.1. Instalacja sterowników NVIDIA (tylko na VM z GPU)

```bash
# Zidentyfikuj rekomendowany sterownik
ubuntu-drivers devices

# Zainstaluj automatycznie (lub konkretną wersję, np. nvidia-driver-535)
ubuntu-drivers autoinstall

# Zainstaluj CUDA Toolkit
apt install nvidia-cuda-toolkit -y

# Restart VM
reboot
```

**Po restarcie - Weryfikacja:**

```bash
nvidia-smi
# Powinna wyświetlić informacje o karcie graficznej
```

### 6.2. Instalacja Miniconda (na obu VM)

**Uwaga:** Instaluj jako użytkownik `picker_app`, **nie jako root**.

```bash
# Pobierz instalator
cd /tmp
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh

# Zaloguj się jako picker_app
su - picker_app

# Uruchom instalator
bash /tmp/Miniconda3-latest-Linux-x86_64.sh

# Podczas instalacji:
# - Akceptuj licencję
# - Domyślna ścieżka: /home/picker_app/miniconda3
# - Na pytanie "Do you wish the installer to initialize Miniconda3?" odpowiedz: yes

# Wyloguj się i zaloguj ponownie jako picker_app
exit
su - picker_app

# Weryfikacja
conda --version
```

---

## 7. Krok 4: Wdrożenie Aplikacji

**Zadanie dla: Deweloper (Mateusz Łabęcki)**

Poniższe kroki wykonam ja, po przygotowaniu środowiska przez IT.

**Uwaga:** Wykonuję te kroki **na obu VM** (TEST i PROD).

### 7.1. Logowanie i klonowanie repozytorium

```bash
# Będąc zalogowanym jako picker_app
cd /app/picker_optimization

# Klonowanie z wewnętrznego repozytorium Git w sieci Logwin
# Użyj protokołu SSH dla bezpieczeństwa
git clone ssh://git@[IP_SERWERA_GIT]/sciezka/do/repo/picker_optimization.git .

# Przykład, jeśli serwer Git jest na maszynie 10.x.x.10:
# git clone ssh://git@10.x.x.10/opt/git/picker_optimization.git .
```

### 7.2. Tworzenie i konfiguracja środowiska Conda

```bash
# Stworzenie środowiska o nazwie 'picker_optimization' z Pythonem 3.12
conda create --name picker_optimization python=3.12 -y

# Aktywacja środowiska
conda activate picker_optimization

# Instalacja zależności z pliku
cd /app/picker_optimization/liewood_wave_optimizer
pip install -r requirements.txt

# Weryfikacja instalacji
streamlit --version
```

### 7.3. Konfiguracja Aplikacji

```bash
# Skopiuj przykładowy plik .env
cp .env.example .env

# Edytuj konfigurację (jeśli potrzebne)
nano .env

# Sprawdź konfigurację constraints
nano config/constraints.yaml
```

---

## 8. Krok 5: Konfiguracja Automatycznego Uruchomienia (systemd)

**Zadanie dla: Dział IT (Szymon, Łukasz) + Deweloper (Mateusz Łabęcki)**

### 8.1. Stworzenie pliku systemd service

**Na obu VM**, proszę stworzyć plik `/etc/systemd/system/picker_app.service`:

```bash
nano /etc/systemd/system/picker_app.service
```

**Zawartość pliku:**

```ini
[Unit]
Description=Picker Optimization Streamlit Application
After=network.target remote-fs.target

[Service]
Type=simple
User=picker_app
Group=picker_app
WorkingDirectory=/app/picker_optimization/liewood_wave_optimizer

# Ścieżka do środowiska Conda
Environment="PATH=/home/picker_app/miniconda3/envs/picker_optimization/bin:/usr/bin:/bin"

# Uruchomienie aplikacji Streamlit
ExecStart=/home/picker_app/miniconda3/envs/picker_optimization/bin/streamlit run streamlit_app.py --server.headless=true --server.port=8501

# Restart przy awarii
Restart=always
RestartSec=10

# Logi
StandardOutput=append:/var/log/picker_app/streamlit.log
StandardError=append:/var/log/picker_app/streamlit_error.log

[Install]
WantedBy=multi-user.target
```

### 8.2. Włączenie i uruchomienie usługi

```bash
# Przeładuj konfigurację systemd
systemctl daemon-reload

# Włącz automatyczne uruchomienie przy starcie systemu
systemctl enable picker_app.service

# Uruchom usługę
systemctl start picker_app.service

# Sprawdź status
systemctl status picker_app.service
```

### 8.3. Dostęp do aplikacji

**VM TEST:**
- URL: `http://[IP_VM_TEST]:8501`
- Przykład: `http://10.x.x.101:8501`

**VM PROD:**
- URL: `http://[IP_VM_PROD]:8501`
- Przykład: `http://10.x.x.102:8501`

---

## 9. Monitorowanie i Logi

**Zadanie dla: Dział IT (Szymon, Łukasz) + Deweloper (Mateusz Łabęcki)**

### 9.1. Logi Aplikacji

**Logi systemd service:**

```bash
# Śledzenie logów w czasie rzeczywistym
journalctl -u picker_app.service -f

# Ostatnie 50 linii
journalctl -u picker_app.service -n 50

# Logi z ostatniej godziny
journalctl -u picker_app.service --since "1 hour ago"
```

**Logi aplikacji:**

```bash
# Logi Streamlit
tail -f /var/log/picker_app/streamlit.log
tail -f /var/log/picker_app/streamlit_error.log

# Logi aplikacji wewnętrzne
tail -f /app/picker_optimization/liewood_wave_optimizer/data/output/liewood_optimizer.log
```

### 9.2. Monitoring GPU (na VM z GPU)

```bash
# Bieżące użycie GPU
nvidia-smi

# Monitoring w czasie rzeczywistym (aktualizacja co 1s)
watch -n 1 nvidia-smi

# Logi GPU
nvidia-smi -q
```

### 9.3. Monitoring Zasobów VM

```bash
# CPU, RAM, procesy
htop

# Użycie dysku
df -h

# Użycie sieci
iftop

# Statystyki I/O
iostat -x 1
```

### 9.4. Rotacja Logów

Dodaj rotację logów, aby nie zapełniały dysku:

```bash
nano /etc/logrotate.d/picker_app
```

**Zawartość:**

```
/var/log/picker_app/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 0640 picker_app picker_app
}
```

---

## 10. Backup i Recovery

**Zadanie dla: Dział IT (Szymon, Łukasz)**

### 10.1. Co należy backupować

| Zasób | Ścieżka | Częstotliwość | Priorytet |
|-------|---------|---------------|-----------|
| Snapshot VM | Proxmox | TEST: tygodniowo, PROD: dziennie | WYSOKI |
| Kod aplikacji | `/app/picker_optimization` | Automatycznie (Git) | ŚREDNI |
| Konfiguracja | `/app/picker_optimization/config/` | Dziennie | WYSOKI |
| Środowisko Conda | `environment.yml` | Po każdej zmianie | ŚREDNI |
| Logi aplikacji | `/var/log/picker_app/` | Opcjonalnie (rotacja) | NISKI |
| Dane wyjściowe | `/data/output/` | Automatycznie (na serwerze plików) | WYSOKI |

### 10.2. Backup środowiska Conda

**Jako picker_app:**

```bash
conda activate picker_optimization
conda env export > /app/picker_optimization/environment_backup.yml
```

### 10.3. Snapshot VM w Proxmox

**Zadanie dla IT:**

```bash
# Stworzenie snapshota przez CLI Proxmox (na hoście)
pvesh create /nodes/[NODE]/qemu/[VMID]/snapshot --snapname "backup-$(date +%Y%m%d)"

# Lub przez GUI Proxmox: VM → Snapshots → Take Snapshot
```

**Harmonogram snapshots:**
- **VM TEST:** Co tydzień (np. każdy poniedziałek)
- **VM PROD:** Codziennie (automatycznie przez cronjob)

### 10.4. Odtworzenie środowiska

**W przypadku awarii:**

```bash
# 1. Przywróć VM ze snapshota w Proxmox
# 2. Lub zainstaluj na nowej VM:

su - picker_app
cd /app/picker_optimization

# Przywróć środowisko Conda z backupu
conda env create -f environment_backup.yml

# Aktywuj środowisko
conda activate picker_optimization

# Restart usługi
sudo systemctl restart picker_app.service
```

---

## 11. Bezpieczeństwo

**Zadanie dla: Dział IT (Szymon, Łukasz)**

### 11.1. Firewall i Dostęp Sieciowy

**Porty wymagane:**

| Port | Protokół | Źródło | Cel | Uwagi |
|------|----------|--------|-----|-------|
| 22 | TCP | Sieć wewnętrzna | VM | SSH (tylko z VPN/bastion host) |
| 8501 | TCP | Sieć wewnętrzna | VM | Streamlit UI (tylko sieć wewnętrzna) |
| 443 | TCP | VM | Internet | Wychodzące (pypi.org, anaconda.com) |
| 2049 | TCP/UDP | VM | Serwer NFS | NFS mount (jeśli używane) |
| 445 | TCP | VM | Serwer SMB | SMB mount (jeśli używane) |

### 11.2. Zalecenia Bezpieczeństwa

✅ **DO:**
- Dostęp SSH tylko przez klucze (wyłączyć hasła)
- Port 8501 dostępny **tylko** z sieci wewnętrznej
- Regularne `apt update && apt upgrade`
- Monitoring logów pod kątem nietypowej aktywności
- Używaj VPN do dostępu zdalnego

❌ **NIE:**
- **NIE** udostępniaj portu 8501 publicznie do internetu
- **NIE** używaj tego samego hasła na TEST i PROD
- **NIE** montuj folderów TEST na VM PROD i odwrotnie

### 11.3. Konfiguracja SSH (opcjonalnie)

```bash
# Edytuj /etc/ssh/sshd_config:
nano /etc/ssh/sshd_config

# Ustaw:
PasswordAuthentication no
PermitRootLogin no
PubkeyAuthentication yes

# Restart SSH
systemctl restart sshd
```

---

## 12. Rozwiązywanie Problemów (Troubleshooting)

### Problem 1: GPU nie jest widoczne (`nvidia-smi` nie działa)

**Objawy:**
```bash
nvidia-smi
# Error: NVIDIA-SMI has failed because it couldn't communicate with the NVIDIA driver
```

**Rozwiązanie:**

```bash
# 1. Sprawdź czy karta jest przekazana do VM
lspci | grep -i nvidia
# Powinna być widoczna

# 2. Sprawdź moduły jądra
lsmod | grep nvidia

# 3. Reinstaluj sterownik
apt purge nvidia-* -y
apt autoremove -y
ubuntu-drivers autoinstall
reboot

# 4. Po restarcie zweryfikuj
nvidia-smi
```

**Jeśli dalej nie działa:** Problem może być z PCI Passthrough w Proxmox - skontaktuj się z IT.

---

### Problem 2: Aplikacja Streamlit nie startuje

**Objawy:**
```bash
systemctl status picker_app.service
# Status: failed / inactive
```

**Rozwiązanie:**

```bash
# 1. Sprawdź logi błędów
journalctl -u picker_app.service -n 100
tail -f /var/log/picker_app/streamlit_error.log

# 2. Sprawdź czy środowisko Conda jest aktywne
su - picker_app
conda env list
conda activate picker_optimization
which streamlit

# 3. Testuj ręcznie
cd /app/picker_optimization/liewood_wave_optimizer
streamlit run streamlit_app.py

# 4. Jeśli działa ręcznie, problem jest w systemd service
# Sprawdź uprawnienia:
ls -la /var/log/picker_app/
chown picker_app:picker_app /var/log/picker_app/*.log
```

---

### Problem 3: Brak dostępu do `/data/input` lub `/data/output`

**Objawy:**
```bash
ls /data/input
# Error: Permission denied / No such file or directory
```

**Rozwiązanie:**

```bash
# 1. Sprawdź czy foldery są zamontowane
df -h | grep /data
mount | grep /data

# 2. Jeśli nie są zamontowane
mount -a

# 3. Sprawdź logi montowania NFS/SMB
dmesg | grep -i nfs
dmesg | grep -i cifs

# 4. Sprawdź uprawnienia
ls -la /data/
# Właściciel powinien być: picker_app:picker_app

# 5. Jeśli problem z uprawnieniami:
chown -R picker_app:picker_app /data/input
chown -R picker_app:picker_app /data/output

# 6. Test zapisu
su - picker_app
touch /data/output/test.txt
rm /data/output/test.txt
```

---

### Problem 4: Aplikacja działa powoli (bez GPU na TEST)

**Objawy:** Optymalizacja trwa bardzo długo na VM TEST

**Wyjaśnienie:** VM TEST może nie mieć przypisanej karty GPU (jeśli mamy tylko jedną). To jest normalne.

**Rozwiązanie:**
- VM TEST służy do testowania funkcjonalności, nie wydajności
- Testy wydajnościowe wykonuj na VM PROD (z GPU)
- Alternatywnie: poproś IT o drugą kartę GPU dla VM TEST

---

### Problem 5: Port 8501 nie jest dostępny z przeglądarki

**Objawy:** `http://[IP_VM]:8501` nie odpowiada

**Rozwiązanie:**

```bash
# 1. Sprawdź czy usługa działa
systemctl status picker_app.service

# 2. Sprawdź czy Streamlit nasłuchuje na porcie
ss -tlnp | grep 8501
netstat -tlnp | grep 8501

# 3. Sprawdź firewall na VM
ufw status
ufw allow 8501/tcp

# 4. Sprawdź firewall na sieci (Zadanie dla IT)
# Może być blokowany na poziomie routera/firewalla

# 5. Test lokalny na VM
curl http://localhost:8501
```

---

## 13. Podział Odpowiedzialności

| Zadanie | Odpowiedzialny | Środowisko |
|---------|----------------|------------|
| Przygotowanie i utrzymanie VM w Proxmox | Dział IT (Szymon, Łukasz) | TEST + PROD |
| Konfiguracja PCI Passthrough dla GPU | Dział IT (Szymon, Łukasz) | PROD (priorytet) |
| Instalacja OS, sterowników NVIDIA, Conda | Dział IT (Szymon, Łukasz) | TEST + PROD |
| Konfiguracja sieci, firewall, użytkowników | Dział IT (Szymon, Łukasz) | TEST + PROD |
| Przygotowanie folderów na serwerze plików | Dział IT + Arkadiusz | TEST + PROD |
| Konfiguracja eksportu danych z Oracle do CSV | Arkadiusz Sobczyk | TEST + PROD |
| Montowanie NFS/SMB na VM | Dział IT (Szymon, Łukasz) | TEST + PROD |
| Wdrożenie i utrzymanie kodu aplikacji | Mateusz Łabęcki | TEST + PROD |
| Zarządzanie środowiskiem Conda i `requirements.txt` | Mateusz Łabęcki | TEST + PROD |
| Konfiguracja systemd service | Dział IT + Mateusz | TEST + PROD |
| Monitoring i logi | Dział IT (Szymon, Łukasz) | TEST + PROD |
| Backup i snapshoty VM | Dział IT (Szymon, Łukasz) | TEST + PROD |

---

## 14. Checklist Wdrożenia

### Etap 1: Przygotowanie Infrastruktury (IT)

**VM TEST:**
- [ ] VM utworzona w Proxmox (`picker-optimization-test`)
- [ ] Ubuntu Server 22.04 LTS zainstalowany
- [ ] Podstawowe narzędzia zainstalowane (`wget`, `git`, `nfs-common`, etc.)
- [ ] Użytkownik `picker_app` utworzony
- [ ] Struktura katalogów (`/app`, `/data/input`, `/data/output`) utworzona
- [ ] Firewall (UFW) skonfigurowany (port 22, 8501)
- [ ] Miniconda zainstalowany jako `picker_app`

**VM PROD:**
- [ ] VM utworzona w Proxmox (`picker-optimization-prod`)
- [ ] Ubuntu Server 22.04 LTS zainstalowany
- [ ] PCI Passthrough dla GPU skonfigurowany
- [ ] Sterowniki NVIDIA i CUDA Toolkit zainstalowane
- [ ] `nvidia-smi` działa poprawnie
- [ ] Podstawowe narzędzia zainstalowane
- [ ] Użytkownik `picker_app` utworzony
- [ ] Struktura katalogów utworzona
- [ ] Firewall skonfigurowany
- [ ] Miniconda zainstalowany jako `picker_app`

### Etap 2: Serwer Plików (IT + Arkadiusz)

- [ ] Foldery utworzone na serwerze plików:
  - [ ] `/exports/picker_test/input`
  - [ ] `/exports/picker_test/output`
  - [ ] `/exports/picker_prod/input`
  - [ ] `/exports/picker_prod/output`
- [ ] NFS/SMB share skonfigurowany
- [ ] Montowanie NFS/SMB na VM TEST (`/data/input`, `/data/output`)
- [ ] Montowanie NFS/SMB na VM PROD (`/data/input`, `/data/output`)
- [ ] Test zapisu do `/data/output` działa

### Etap 3: Wdrożenie Aplikacji (Mateusz)

**Na obu VM:**
- [ ] Repozytorium sklonowane do `/app/picker_optimization`
- [ ] Środowisko Conda `picker_optimization` utworzone
- [ ] Zależności zainstalowane (`pip install -r requirements.txt`)
- [ ] Plik `.env` skonfigurowany
- [ ] `constraints.yaml` dostosowany do środowiska (TEST/PROD)
- [ ] Systemd service utworzony (`/etc/systemd/system/picker_app.service`)
- [ ] Usługa włączona i uruchomiona (`systemctl enable/start picker_app.service`)
- [ ] Aplikacja dostępna przez przeglądarkę (`http://[IP]:8501`)

### Etap 4: Weryfikacja (IT + Mateusz)

**VM TEST:**
- [ ] Aplikacja uruchamia się automatycznie po restarcie VM
- [ ] Dane wejściowe są widoczne w `/data/input`
- [ ] Aplikacja zapisuje wyniki do `/data/output`
- [ ] Logi są zapisywane poprawnie (`/var/log/picker_app/`)
- [ ] Test optymalizacji na małym zestawie danych

**VM PROD:**
- [ ] GPU jest widoczne (`nvidia-smi`)
- [ ] Aplikacja uruchamia się automatycznie po restarcie VM
- [ ] Dane produkcyjne są widoczne w `/data/input`
- [ ] Aplikacja zapisuje wyniki do `/data/output`
- [ ] Logi są zapisywane poprawnie
- [ ] Test optymalizacji z GPU działa szybciej niż bez GPU

### Etap 5: Backup i Monitoring (IT)

- [ ] Automatyczne snapshoty VM skonfigurowane (Proxmox)
  - [ ] TEST: tygodniowo
  - [ ] PROD: dziennie
- [ ] Rotacja logów skonfigurowana (`/etc/logrotate.d/picker_app`)
- [ ] Monitoring zasobów VM skonfigurowany (opcjonalnie: Prometheus/Grafana)
- [ ] Dokumentacja przekazana zespołowi IT

---

## 15. Kontakt i Wsparcie

**W razie problemów technicznych:**

| Obszar | Kontakt |
|--------|---------|
| Infrastruktura VM, Proxmox, GPU | Szymon, Łukasz (IT) |
| Eksport danych z Oracle, SQL | Arkadiusz Sobczyk |
| Kod aplikacji, Conda, Python | Mateusz Łabęcki |
| Ogólne wsparcie | Zespół IT Logwin Poland |

**Ważne linki:**
- Proxmox PCI Passthrough: https://pve.proxmox.com/wiki/PCI_Passthrough
- NVIDIA Driver Installation: https://docs.nvidia.com/datacenter/tesla/tesla-installation-notes/
- Conda Documentation: https://docs.conda.io/
- Streamlit Documentation: https://docs.streamlit.io/

---

**Koniec Dokumentu**

*Wersja 3.0 - Pełna separacja środowisk TEST i PROD z montowaniem folderów, systemd service, monitoringiem i troubleshooting.*
