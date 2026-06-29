# Selkies Fresh Instance Setup (Final Concise Commands)

## 1. Install Antigravity IDE (Persistent)

### Download

Download **Antigravity IDE Linux `.tar.gz`** using Firefox.

Example:

```
~/Downloads/Antigravity IDE.tar.gz
```

### Extract into persistent Apps directory

```bash
mkdir -p ~/Apps

tar -xzf "$HOME/Downloads/Antigravity IDE.tar.gz" -C "$HOME/Apps"

mv "$HOME/Apps/Antigravity IDE" "$HOME/Apps/Antigravity"
```

---

## Start Antigravity

Always run with `--no-sandbox` in Selkies:

```bash
~/Apps/Antigravity/antigravity --no-sandbox
```

---

# 2. Configure Firefox as Default Browser

Antigravity OAuth uses `xdg-open`, so Firefox must be default.

### Set Firefox

```bash
xdg-settings set default-web-browser firefox.desktop

xdg-mime default firefox.desktop x-scheme-handler/http

xdg-mime default firefox.desktop x-scheme-handler/https
```

### Verify

```bash
xdg-settings get default-web-browser

xdg-mime query default x-scheme-handler/http

xdg-mime query default x-scheme-handler/https
```

Expected:

```
firefox.desktop
firefox.desktop
firefox.desktop
```

### Test

```bash
xdg-open https://accounts.google.com
```

It should open in Firefox.

---

# 3. Install PostgreSQL (Persistent)

## Install PostgreSQL binaries

```bash
sudo apt update

sudo apt install postgresql-16
```

---

## Copy binaries to persistent Apps

```bash
mkdir -p ~/Apps/PostgreSQL

cp -r /usr/lib/postgresql/16/* ~/Apps/PostgreSQL/
```

---

## Create persistent database directories

```bash
mkdir -p ~/Postgres/data
mkdir -p ~/Postgres/logs
mkdir -p ~/Postgres/run
```

---

## Initialize database cluster

```bash
~/Apps/PostgreSQL/bin/initdb -D ~/Postgres/data
```

---

## Fix socket location

```bash
sed -i "s|^#\?unix_socket_directories.*|unix_socket_directories = '/home/ubuntu/Postgres/run'|" ~/Postgres/data/postgresql.conf
```

---

## Create startup script

```bash
nano ~/Postgres/start.sh
```

Paste:

```bash
#!/bin/bash

export PATH="$HOME/Apps/PostgreSQL/bin:$PATH"

mkdir -p "$HOME/Postgres/logs"
mkdir -p "$HOME/Postgres/run"

pg_ctl \
-D "$HOME/Postgres/data" \
-l "$HOME/Postgres/logs/postgres.log" \
start
```

Make executable:

```bash
chmod +x ~/Postgres/start.sh
```

---

## Create stop script

```bash
nano ~/Postgres/stop.sh
```

Paste:

```bash
#!/bin/bash

export PATH="$HOME/Apps/PostgreSQL/bin:$PATH"

pg_ctl \
-D "$HOME/Postgres/data" \
stop
```

Make executable:

```bash
chmod +x ~/Postgres/stop.sh
```

---

## Stop temporary APT PostgreSQL

```bash
sudo pg_ctlcluster 16 main stop
```

---

## Start your persistent PostgreSQL

```bash
~/Postgres/start.sh
```

---

## Create PostgreSQL user and database

Connect:

```bash
~/Apps/PostgreSQL/bin/psql \
-h ~/Postgres/run \
postgres
```

Inside PostgreSQL:

```sql
CREATE ROLE postgres WITH LOGIN SUPERUSER PASSWORD 'root';

CREATE DATABASE laas;

\q
```

---

## Test application connection

```bash
psql "postgresql://postgres:root@localhost:5432/laas"
```

Expected:

```
laas=#
```

---

# Daily Usage After Container Restart

## Start PostgreSQL

```bash
~/Postgres/start.sh
```

---

## Start Antigravity

```bash
~/Apps/Antigravity/antigravity --no-sandbox
```

---

## Connect to PostgreSQL

Interactive shell:

```bash
psql "postgresql://postgres:root@localhost:5432/laas"
```

Run a one-line query:

```bash
psql "postgresql://postgres:root@localhost:5432/laas" \
-c "SELECT * FROM users;"
```

---

# Application Connection String

For Node.js, Python, Prisma, etc.:

```env
DATABASE_URL=postgresql://postgres:root@localhost:5432/laas
```

---

# Final Persistent Layout

```
/home/ubuntu
│
├── Apps
│   ├── Antigravity
│   └── PostgreSQL
│
└── Postgres
    ├── data      (all databases)
    ├── logs
    ├── run
    ├── start.sh
    └── stop.sh
```

---

## Final Result

* ✅ Antigravity IDE persists across new containers
* ✅ Google OAuth works via Firefox
* ✅ PostgreSQL binaries persist
* ✅ PostgreSQL databases persist
* ✅ PostgreSQL runs on `localhost:5432`
* ✅ Works without `systemd`
* ✅ New container + same `/home/ubuntu` storage = your complete workspace restored

This is the exact setup path that was tested and debugged successfully in your Selkies container environment.


Anaconda Env setup for python venv!!
# Download Miniconda installer
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O /home/ubuntu/miniconda.sh

# Install into home dir
bash /home/ubuntu/miniconda.sh -b -p /home/ubuntu/miniconda3

# Remove installer
rm /home/ubuntu/miniconda.sh

# Init conda for bash
/home/ubuntu/miniconda3/bin/conda init bash

# Reload shell
source /home/ubuntu/.bashrc

# Verify
conda --version

example conda env setup!
conda create -n torch-env python=3.11 -y
conda activate torch-env
pip install torch --index-url https://download.pytorch.org/whl/cu128 -q
python3 -c "import torch; print(torch.__version__); print(torch.cuda.is_available())"
