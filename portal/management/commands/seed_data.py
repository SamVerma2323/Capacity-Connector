from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from portal.models import Course, Lesson


class Command(BaseCommand):
    help = 'Seeds realistic sample courses, lessons, and default admin into database'

    def handle(self, *args, **options):
        # 1. Ensure default admin superuser exists
        admin_user = User.objects.filter(username='admin').first()
        if not admin_user:
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write(self.style.SUCCESS("Created default superuser: admin / admin123"))
        else:
            admin_user.is_staff = True
            admin_user.is_superuser = True
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("Verified admin superuser exists: admin / admin123"))

        # 2. Seed courses if none exist
        if Course.objects.exists():
            self.stdout.write(self.style.WARNING("Courses already exist in database. Skipping course seed."))
            return

        courses_data = [
            {
                'title': 'Introduction to Digital Literacy and Modern Tools',
                'description': 'A foundational capacity-building program designed to familiarize students and professionals with digital workplace ecosystems, collaborative cloud software, and cybersecurity awareness.',
                'category': 'Digital Literacy',
                'instructor': 'Dr. Rajesh Kumar',
                'duration': '3 Weeks',
                'level': 'Beginner',
                'lessons': [
                    {
                        'title': 'Basics of Digital Ecosystems and Cloud Computing',
                        'order': 1,
                        'content': (
                            "In this lesson, we explore the essential pillars of modern digital platforms.\n\n"
                            "1. The Cloud Paradigm: Transition from traditional desktop silos to decentralized, "
                            "collaborative environments such as Google Workspace, Microsoft 365, and cloud storage.\n\n"
                            "2. Digital Identity & Hygiene: Understanding how credentials, identity providers, and "
                            "multi-factor authentication safeguard institutional data.\n\n"
                            "3. Key Takeaway: Digital capacity begins with confident navigation of software tools and "
                            "understanding the flow of information across interconnected services."
                        )
                    },
                    {
                        'title': 'Online Collaboration and Digital Communication Etiquette',
                        'order': 2,
                        'content': (
                            "Effective remote and hybrid teams rely on structured asynchronous and synchronous communication.\n\n"
                            "1. Channels vs. Direct Messages: When to use structured threads, emails, and documentation.\n\n"
                            "2. Version Control for Documents: Leveraging real-time comments, revision history, and shared edit permissions.\n\n"
                            "3. Meeting Efficiency: Preparation of agendas, recording summaries, and digital follow-up action items."
                        )
                    },
                    {
                        'title': 'Information Security and Safe Browsing Practices',
                        'order': 3,
                        'content': (
                            "Security is everyone's responsibility in a modern connected organization.\n\n"
                            "1. Phishing Vectors: Recognizing deceptive sender domains, urgent calls-to-action, and malicious attachments.\n\n"
                            "2. Password Best Practices: Utilizing passphrase methodology and password vaults.\n\n"
                            "3. Safe Data Handling: Preventing data leaks and maintaining compliance with data protection standards."
                        )
                    }
                ]
            },
            {
                'title': 'Modern Web Development Fundamentals',
                'description': 'Master the core web technologies that drive the internet. Learn semantic HTML5 structure, clean responsive styling with CSS, and interactive client scripting.',
                'category': 'Web Development',
                'instructor': 'Prof. Anita Sharma',
                'duration': '5 Weeks',
                'level': 'Beginner',
                'lessons': [
                    {
                        'title': 'Anatomy of the Modern Web: HTML5 & Semantic Markup',
                        'order': 1,
                        'content': (
                            "HTML is the structural backbone of every web application.\n\n"
                            "1. Semantic Tags: Why replacing generic <div> tags with <header>, <nav>, <main>, <article>, and <footer> improves SEO and accessibility.\n\n"
                            "2. Forms & Inputs: Form controls, input types (email, date, number), labels, and accessible ARIA attributes.\n\n"
                            "3. Document Hierarchy: Organizing headings from h1 to h6 to ensure assistive screen readers interpret page flow accurately."
                        )
                    },
                    {
                        'title': 'Styling and Responsive Layouts with CSS & Flexbox',
                        'order': 2,
                        'content': (
                            "CSS turns raw markup into compelling, accessible user interfaces.\n\n"
                            "1. Box Model: Understanding margin, border, padding, and content dimensions.\n\n"
                            "2. Flexbox Essentials: Utilizing display: flex, justify-content, align-items, and flex-wrap for fluid 1D alignment.\n\n"
                            "3. Media Queries: Designing mobile-first experiences that adapt gracefully to tablets and large desktop monitors."
                        )
                    },
                    {
                        'title': 'Dynamic Interfaces with JavaScript Basics',
                        'order': 3,
                        'content': (
                            "JavaScript introduces behavior and reactivity to static HTML documents.\n\n"
                            "1. DOM Manipulation: Selecting elements with querySelector, handling click events, and toggling visual classes.\n\n"
                            "2. Asynchronous Operations: Introduction to Fetch API, Promises, and handling JSON responses from web servers.\n\n"
                            "3. Event Listeners: Creating responsive forms with instant client-side feedback."
                        )
                    }
                ]
            },
            {
                'title': 'Data Analysis & Management Essentials',
                'description': 'Understand how data is structured, queried, and visualized. Covers SQL fundamentals, relational table design, and data-driven decision making for capacity building.',
                'category': 'Data Analysis',
                'instructor': 'Er. Sandeep Verma',
                'duration': '4 Weeks',
                'level': 'Intermediate',
                'lessons': [
                    {
                        'title': 'Fundamentals of Relational Databases and SQL',
                        'order': 1,
                        'content': (
                            "Relational databases like MySQL organize enterprise data in structured tabular formats.\n\n"
                            "1. Relational Concepts: Primary Keys, Foreign Keys, One-to-Many and Many-to-Many relationships.\n\n"
                            "2. Basic Querying: SELECT, WHERE, ORDER BY, GROUP BY, and aggregate calculations (COUNT, AVG, SUM).\n\n"
                            "3. Joins: Combining relational records across multiple tables using INNER JOIN and LEFT JOIN."
                        )
                    },
                    {
                        'title': 'Data Cleansing, Transformation and Integrity',
                        'order': 2,
                        'content': (
                            "Raw data is rarely pristine. In this lesson, we study preparation techniques.\n\n"
                            "1. Handling Missing Data: Imputation strategies versus record exclusion.\n\n"
                            "2. Normalization: Eliminating data redundancy and maintaining database integrity through 1NF, 2NF, and 3NF.\n\n"
                            "3. Data Validation: Establishing constraints (NOT NULL, UNIQUE, CHECK) at the database layer."
                        )
                    },
                    {
                        'title': 'Visualizing Insights and Business Metrics',
                        'order': 3,
                        'content': (
                            "Translating raw data points into actionable graphical narratives.\n\n"
                            "1. Choosing the Right Chart: Bar charts for categories, line charts for trends over time, scatter plots for correlation.\n\n"
                            "2. Dashboard Construction: Creating clear key performance indicator (KPI) cards.\n\n"
                            "3. Interpretation: Avoiding common misleading visual biases."
                        )
                    }
                ]
            },
            {
                'title': 'Python Programming for Capacity Enhancement',
                'description': 'Learn Python from the ground up. Focuses on pragmatic programming, writing clean functions, working with structured data, and automating routine computational tasks.',
                'category': 'Programming',
                'instructor': 'Dr. Priya Mehta',
                'duration': '6 Weeks',
                'level': 'Beginner',
                'lessons': [
                    {
                        'title': 'Python Setup, Syntax, and Core Data Structures',
                        'order': 1,
                        'content': (
                            "Python is renowned for its readability, versatility, and rich ecosystem.\n\n"
                            "1. Primitive Types: Integers, floats, booleans, and strings.\n\n"
                            "2. Collections: Working with lists, dictionaries, tuples, and sets.\n\n"
                            "3. Control Flow: if/elif/else conditions and looping with for and while."
                        )
                    },
                    {
                        'title': 'Functions, Modularity, and File Handling',
                        'order': 2,
                        'content': (
                            "Writing clean, reusable modular code.\n\n"
                            "1. Function Definitions: def syntax, parameters, default arguments, and return statements.\n\n"
                            "2. Modules & Packages: Importing built-in standard library tools (os, sys, datetime).\n\n"
                            "3. File I/O: Reading and writing text, CSV, and JSON files using context managers (with open)."
                        )
                    },
                    {
                        'title': 'Building Practical Automation Scripts',
                        'order': 3,
                        'content': (
                            "Apply programming skills to solve real-world productivity challenges.\n\n"
                            "1. Scripting Workflow: Automating file organization, renaming, and batch processing.\n\n"
                            "2. Exception Handling: Utilizing try/except blocks to build resilient automation pipelines.\n\n"
                            "3. Next Steps: Preparing for web frameworks like Django and data libraries like pandas."
                        )
                    }
                ]
            }
        ]

        for c_data in courses_data:
            lessons = c_data.pop('lessons')
            course = Course.objects.create(**c_data)
            self.stdout.write(self.style.SUCCESS(f"Created Course: {course.title}"))
            for l_data in lessons:
                Lesson.objects.create(course=course, **l_data)
                self.stdout.write(f"  - Lesson {l_data['order']}: {l_data['title']}")

        self.stdout.write(self.style.SUCCESS("Database seeded successfully with courses and lessons!"))
