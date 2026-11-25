# CAPACITY CONNECT
> **Digital Capacity Building and Learning Management Portal**  
> *A clean, functional, and modern semester project built with Python, Django, MySQL, and Tailwind CSS.*

---

## 1. Project Overview

**CAPACITY CONNECT** is a centralized digital learning platform designed to facilitate skill development and capacity building. The portal enables learners to explore structured courses, register, track learning progress across individual text lessons, and submit course evaluations. Administrators can manage courses, curriculum lessons, student enrollments, and reviews through the Django Admin interface.

---

## 2. Technology Stack

- **Backend:** Python 3.14 + Django 5.1
- **Database:** MySQL 8.0 (Local instance via `mysqlclient`)
- **Database Access:** Django ORM & Migrations
- **Authentication:** Django Built-in User Authentication & Sessions
- **Frontend:** Django Templates + Tailwind CSS (via CDN)
- **Styling Palette:** Deep Navy (`#142D4E`), Off-White (`#F7F8F5`), Lime (`#D9F36B`), Soft Green (`#E7EEE8`)

---

## 3. Core Features

### Public Portal
- **Home Page (`/`):** Hero section, platform highlights, featured courses from database, platform benefits, and calls-to-action.
- **About Page (`/about/`):** Objectives, academic context, and principles of the portal.
- **Course Catalog (`/courses/`):** Browse all available programs with live keyword search, category filtering, and skill-level filtering.
- **Course Detail (`/courses/<id>/`):** Comprehensive program details, instructor info, sequential curriculum outline, average ratings, and one-click enrollment.

### User Accounts & Authentication
- **User Registration (`/register/`):** Styled form with first name, last name, username, email, and password validation. Automatically logs the user in upon creation.
- **User Login (`/login/`):** Secure Django session authentication with error feedback and `next` redirect handling.
- **User Logout (`/logout/`):** Safe session termination with status notifications.

### Student Experience
- **Student Dashboard (`/dashboard/`):** Live KPI metric cards (Enrolled Courses, Lessons Finished, 100% Completed Programs), quick resume buttons, and progress meters.
- **My Learning (`/my-learning/`):** Dedicated page displaying all enrolled courses, completion percentages, and direct links to continue lessons.
- **Text-Based Lesson Reader (`/courses/<id>/lessons/<id>/`):** Sequential reading interface protected by enrollment verification. Includes next/prev navigation and an interactive curriculum checklist.
- **Progress Tracking (`/toggle/`):** One-click lesson completion toggling that persists in MySQL and dynamically updates course progress.
- **Course Feedback (`/feedback/`):** 1-to-5 star rating and comment form restricted to enrolled students. Reviews display publicly on the course overview.

### Administration
- **Django Admin (`/admin/`):** Fully configured with search fields, list filters, inline lesson editors, and status metrics for Courses, Lessons, Enrollments, Progress, and Feedbacks.

---

## 4. Setup & Running Instructions

### Step 1: Virtual Environment
Ensure you have Python installed. Activate the existing virtual environment or create a new one:

```powershell
# On Windows PowerShell
.\venv\Scripts\Activate.ps1
```

### Step 2: Dependencies
Install dependencies from `requirements.txt`:

```bash
pip install -r requirements.txt
```

### Step 3: MySQL Database Configuration
Ensure MySQL Server is running locally. Create the database:

```sql
CREATE DATABASE IF NOT EXISTS capacity_connect CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Configure credentials in `.env` located at the root of the project:

```env
DB_NAME=capacity_connect
DB_USER=root
DB_PASSWORD=YOUR_MYSQL_PASSWORD
DB_HOST=127.0.0.1
DB_PORT=3306
```

### Step 4: Apply Database Migrations
Run Django migrations to create the required tables in MySQL:

```bash
python manage.py migrate
```

### Step 5: Seed Sample Data
Populate realistic capacity building courses and lessons:

```bash
python manage.py seed_data
```

### Step 6: Start the Development Server
Launch the local web server:

```bash
python manage.py runserver
```

Open your browser and navigate to:
**`http://127.0.0.1:8000/`**

---

## 5. Pre-Configured Demonstration Accounts

| Role | Username | Password | Notes |
|---|---|---|---|
| **Administrator** | `admin` | `admin123` | Full access to `/admin/` portal |
| **Demo Student** | `student_test_1` | `StrongPass123!` | Active student with enrolled course and progress |

*You can also register new student accounts directly through the `/register/` page.*

---

## 6. Project Structure

```
Sem 7 Project/
├── capacity_connect/           # Django project configuration
│   ├── settings.py             # MySQL database, templates, static settings
│   ├── urls.py                 # Root URL routing
│   ├── wsgi.py
│   └── asgi.py
├── portal/                     # Core application
│   ├── models.py               # Course, Lesson, Enrollment, LessonProgress, Feedback
│   ├── views.py                # Public, Auth, Student, Lesson & Feedback views
│   ├── urls.py                 # Application URL endpoints
│   ├── forms.py                # Register, Login, Feedback forms with Tailwind styling
│   ├── admin.py                # Admin site configuration & inlines
│   └── management/commands/    # Custom seed_data management command
├── templates/
│   ├── base.html               # Shared layout, Tailwind config, alert messages
│   ├── includes/
│   │   ├── navbar.html         # Responsive sticky header & auth states
│   │   └── footer.html         # Portal footer with quick links
│   └── portal/
│       ├── home.html           # Landing page with featured courses
│       ├── about.html          # About initiative page
│       ├── course_list.html    # Course catalog with search & filters
│       ├── course_detail.html  # Course overview, curriculum, feedback
│       ├── register.html       # Student registration page
│       ├── login.html          # Student login page
│       ├── dashboard.html      # Protected student KPI dashboard
│       ├── my_learning.html    # Enrolled courses list with progress
│       ├── lesson_detail.html  # Reading interface & progress toggle
│       └── submit_feedback.html# Course review form
├── static/
│   └── css/styles.css          # Custom styling additions
├── media/                      # Uploaded files and course images
├── .env                        # Local database credentials (not in Git)
├── .gitignore                  # Git exclusion rules
├── requirements.txt            # Python dependencies
└── manage.py                   # Django CLI entrypoint
```
