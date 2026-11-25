# Deployment Guide — CAPACITY CONNECT

## Deploy on Render (Recommended — Free Tier)

Render gives you a **free web server + free PostgreSQL database** — perfect for a semester project.

> Django's ORM makes this seamless: your models, views, and templates work the same on PostgreSQL as on MySQL. No code changes needed.

---

### Step 1: Push to GitHub

If you haven't already:

```bash
cd "c:\Users\Sanyam Verma\Desktop\Sem 7 Project"
git init
git add .
git commit -m "Capacity Connect - ready for deployment"
```

Create a new repo on [github.com/new](https://github.com/new) (name it `capacity-connect`), then:

```bash
git remote add origin https://github.com/YOUR_USERNAME/capacity-connect.git
git branch -M main
git push -u origin main
```

---

### Step 2: Deploy on Render (One-Click)

1. Go to [render.com](https://render.com) → **Sign up** (free, use GitHub login)

2. Click **New +** → **Blueprint** → Connect your `capacity-connect` repo

3. Render reads `render.yaml` and automatically sets up:
   - ✅ Web service (Python)
   - ✅ PostgreSQL database (free)
   - ✅ Environment variables (SECRET_KEY auto-generated)

4. Click **Apply** → Wait 2-3 minutes for the build

5. **Done!** Your site is live at `https://capacity-connect.onrender.com` 🎉

---

### Step 2 (Alternative): Manual Setup on Render

If Blueprint doesn't work, set it up manually:

#### A. Create PostgreSQL Database
1. Render Dashboard → **New +** → **PostgreSQL**
2. Name: `capacity-connect-db`, Plan: **Free**
3. Click **Create Database**
4. Copy the **Internal Database URL** (you'll need it next)

#### B. Create Web Service
1. **New +** → **Web Service** → Connect your GitHub repo
2. Settings:
   - **Name:** `capacity-connect`
   - **Runtime:** Python
   - **Build Command:** `./build.sh`
   - **Start Command:** `gunicorn capacity_connect.wsgi:application`
   - **Plan:** Free

3. Add these **Environment Variables:**

   | Key | Value |
   |-----|-------|
   | `DATABASE_URL` | *(paste the Internal Database URL from step A)* |
   | `SECRET_KEY` | *(click "Generate" or paste a random 50+ char string)* |
   | `DEBUG` | `False` |
   | `ALLOWED_HOSTS` | `.onrender.com` |
   | `PYTHON_VERSION` | `3.12.8` |

4. Click **Create Web Service** → Wait for build to finish

---

### Step 3: Create Admin Account

After deployment, go to your Render web service → **Shell** tab, and run:

```bash
python manage.py createsuperuser
```

Enter your admin username, email, and password.

---

### Step 4: Access Your Site

- **Website:** `https://capacity-connect.onrender.com`
- **Admin Panel:** `https://capacity-connect.onrender.com/admin/`

> **Note:** Render's free tier spins down after 15 minutes of inactivity. The first request after that takes ~30 seconds to wake up. This is normal for free tier.

---

## Updating After Deployment

Just push to GitHub — Render auto-deploys:

```bash
git add .
git commit -m "Updated feature"
git push
```

Render will automatically run `build.sh` (migrations + collectstatic) and restart.

---

## How It Works

| Component | Local (Your PC) | Render (Production) |
|---|---|---|
| **Database** | MySQL 8.0 | PostgreSQL (free) |
| **Web Server** | Django dev server | Gunicorn |
| **Static Files** | Django serves them | WhiteNoise |
| **DEBUG** | True | False |
| **URL** | localhost:8000 | capacity-connect.onrender.com |

Django ORM handles MySQL ↔ PostgreSQL differences automatically — your models, queries, and views work identically on both.

---

## Files Added for Deployment

| File | Purpose |
|---|---|
| `render.yaml` | Render Blueprint — one-click deploy configuration |
| `build.sh` | Build script — installs deps, runs migrations, collects static |
| `requirements.txt` | Updated with gunicorn, whitenoise, psycopg2, dj-database-url |
| `.env.example` | Template for environment variables |
| `DEPLOY.md` | This guide |

---

## Local Development (Unchanged)

Your local setup still uses MySQL as before. Nothing has changed for local development:

```bash
cd "c:\Users\Sanyam Verma\Desktop\Sem 7 Project"
.\venv\Scripts\activate
python manage.py runserver
```

The `.env` file still points to your local MySQL. The production settings only activate when `DATABASE_URL` is set (which Render does automatically).

