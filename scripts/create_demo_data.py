#!/usr/bin/env python3
"""
SIWES Placement Portal - Demo Data Seeding Script
Populates coordinator/admin accounts, students, accredited employers, 
placement listings, candidate applications, training logbooks, and messaging threads.
"""
import os
import sys

# Add the backend directory to Python path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Auto-detect and switch to virtual environment if current interpreter lacks dependencies
try:
    import django
    import django_rest_passwordreset
except ImportError:
    candidate_venvs = [
        os.path.join(BASE_DIR, 'swis_venv', 'bin', 'python'),
        os.path.join(BASE_DIR, 'swis_venv', 'bin', 'python3'),
        os.path.join(BASE_DIR, 'venv', 'bin', 'python'),
        os.path.join(BASE_DIR, 'venv', 'bin', 'python3'),
        os.path.join(BASE_DIR, '.venv', 'bin', 'python'),
        os.path.join(BASE_DIR, '.venv', 'bin', 'python3'),
        os.path.join(BASE_DIR, 'swis_venv', 'Scripts', 'python.exe'),
        os.path.join(BASE_DIR, 'venv', 'Scripts', 'python.exe'),
    ]
    venv_python = None
    for candidate in candidate_venvs:
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            venv_python = candidate
            break

    if venv_python and os.path.abspath(sys.executable) != os.path.abspath(venv_python):
        print(f"Switching to project virtual environment interpreter: {venv_python}")
        os.execv(venv_python, [venv_python] + sys.argv)
    else:
        print("Error: Django or required dependencies not found.")
        print(f"Please activate your virtual environment: source {os.path.join(BASE_DIR, 'swis_venv', 'bin', 'activate')}")
        sys.exit(1)

# Configure Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.core.management import call_command
from django.contrib.auth import get_user_model
from django.utils import timezone
from accounts.models import Student, Company, NotificationPreference
from placements.models import Placement
from applications.models import Application, ApplicationTimeline
from tracking.models import Tracking, ProgressReport
from messaging.models import Conversation, Message

User = get_user_model()


def create_demo_data():
    print("=" * 60)
    print("SIWES Placement Portal - Seeding Demo Data")
    print("=" * 60)

    # 0. Ensure database tables exist before querying/inserting
    print("\n[1/6] Verifying database schema & migrations...")
    call_command('migrate', interactive=False)
    print("✓ Database schema verified and up to date.")

    # 1. Create Coordinator & Admin accounts (superusers)
    print("\n[2/6] Provisioning Coordinator & Admin accounts...")
    coordinator, coord_created = User.objects.get_or_create(
        username='coordinator',
        defaults={
            'email': 'coordinator@siwes.edu.ng',
            'role': 'coordinator',
            'first_name': 'SIWES',
            'last_name': 'Coordinator',
            'is_staff': True,
            'is_superuser': True,
        }
    )
    if coord_created:
        coordinator.set_password('Coord123!')
        coordinator.save()
        print("  ✓ Coordinator created (username: coordinator, password: Coord123!)")
    else:
        coordinator.is_staff = True
        coordinator.is_superuser = True
        coordinator.role = 'coordinator'
        coordinator.save()
        print("  ✓ Coordinator verified (username: coordinator)")
    NotificationPreference.objects.get_or_create(user=coordinator)

    # Provision 'admin' account as detailed in handover documentation
    admin_user, admin_created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@siwes.edu.ng',
            'role': 'coordinator',
            'first_name': 'System',
            'last_name': 'Administrator',
            'is_staff': True,
            'is_superuser': True,
        }
    )
    if admin_created:
        admin_user.set_password('admin123')
        admin_user.save()
        print("  ✓ System Admin created (username: admin, password: admin123)")
    else:
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.role = 'coordinator'
        admin_user.save()
        print("  ✓ System Admin verified (username: admin)")
    NotificationPreference.objects.get_or_create(user=admin_user)

    # 2. Create Students
    print("\n[3/6] Provisioning Student Trainees...")
    students_data = [
        {
            'username': 'john_doe',
            'email': 'john@student.edu.ng',
            'matric': 'CSC/2020/001',
            'dept': 'Computer Science',
            'level': '400',
            'first_name': 'John',
            'last_name': 'Doe',
            'phone': '08012345678',
        },
        {
            'username': 'jane_smith',
            'email': 'jane@student.edu.ng',
            'matric': 'CSC/2020/002',
            'dept': 'Computer Science',
            'level': '400',
            'first_name': 'Jane',
            'last_name': 'Smith',
            'phone': '08023456789',
        },
        {
            'username': 'mike_ade',
            'email': 'mike@student.edu.ng',
            'matric': 'ENG/2020/001',
            'dept': 'Electrical Engineering',
            'level': '400',
            'first_name': 'Mike',
            'last_name': 'Ade',
            'phone': '08034567890',
        },
    ]

    students = {}
    for data in students_data:
        user, u_created = User.objects.get_or_create(
            username=data['username'],
            defaults={
                'email': data['email'],
                'role': 'student',
                'first_name': data['first_name'],
                'last_name': data['last_name'],
                'phone': data['phone'],
            }
        )
        if u_created:
            user.set_password('Student123!')
            user.save()
            print(f"  ✓ Student {data['username']} created (password: Student123!)")
        else:
            user.role = 'student'
            user.first_name = data['first_name']
            user.last_name = data['last_name']
            user.email = data['email']
            user.save()
            print(f"  ✓ Student {data['username']} verified")

        NotificationPreference.objects.get_or_create(user=user)

        student, s_created = Student.objects.get_or_create(
            user=user,
            defaults={
                'matric_no': data['matric'],
                'department': data['dept'],
                'level': data['level'],
            }
        )
        if not s_created:
            student.matric_no = data['matric']
            student.department = data['dept']
            student.level = data['level']
            student.save()

        students[data['username']] = student

    # 3. Create Companies
    print("\n[4/6] Provisioning Host Employers...")
    companies_data = [
        {
            'username': 'techcorp',
            'name': 'Tech Corp Nigeria',
            'industry': 'Technology',
            'address': '123 Tech Street, Victoria Island, Lagos',
            'phone': '08098765432',
        },
        {
            'username': 'datasys',
            'name': 'Data Systems Ltd',
            'industry': 'Data Analytics',
            'address': '45 Data Avenue, Ikeja, Lagos',
            'phone': '08087654321',
        },
        {
            'username': 'webdev',
            'name': 'WebDev Solutions',
            'industry': 'Software Development',
            'address': '78 Code Road, Yaba, Lagos',
            'phone': '08076543210',
        },
    ]

    companies = {}
    for data in companies_data:
        user, u_created = User.objects.get_or_create(
            username=data['username'],
            defaults={
                'email': f"{data['username']}@company.com",
                'role': 'company',
                'first_name': data['name'],
                'phone': data['phone'],
            }
        )
        if u_created:
            user.set_password('Company123!')
            user.save()
            print(f"  ✓ Company {data['name']} user created (password: Company123!)")
        else:
            user.role = 'company'
            user.first_name = data['name']
            user.save()
            print(f"  ✓ Company {data['name']} user verified")

        NotificationPreference.objects.get_or_create(user=user)

        company, c_created = Company.objects.get_or_create(
            user=user,
            defaults={
                'company_name': data['name'],
                'industry': data['industry'],
                'address': data['address'],
                'website': f"https://www.{data['username']}.com",
            }
        )
        if not c_created:
            company.company_name = data['name']
            company.industry = data['industry']
            company.address = data['address']
            company.website = f"https://www.{data['username']}.com"
            company.save()

        companies[data['username']] = company

    # 4. Create Placements
    print("\n[5/6] Provisioning Placement Openings...")
    techcorp = companies['techcorp']
    datasys = companies['datasys']
    webdev = companies['webdev']

    placements_data = [
        {
            'company': techcorp,
            'title': 'Frontend Developer Intern',
            'description': 'Join our team to build modern web applications using React and Next.js.',
            'requirements': 'HTML, CSS, JavaScript, React',
            'location': 'Victoria Island, Lagos',
            'state': 'Lagos',
            'slots': 3,
            'duration_months': 6,
            'stipend': '50,000 NGN/month',
            'status': 'open',
        },
        {
            'company': techcorp,
            'title': 'Backend Developer Intern',
            'description': 'Work on our Django-based microservices architecture and REST APIs.',
            'requirements': 'Python, Django, PostgreSQL, REST APIs',
            'location': 'Victoria Island, Lagos',
            'state': 'Lagos',
            'slots': 2,
            'duration_months': 6,
            'stipend': '50,000 NGN/month',
            'status': 'open',
        },
        {
            'company': datasys,
            'title': 'Data Analyst Intern',
            'description': 'Analyze large datasets and create actionable operational insights.',
            'requirements': 'Python, SQL, Excel, Power BI',
            'location': 'Ikeja, Lagos',
            'state': 'Lagos',
            'slots': 4,
            'duration_months': 6,
            'stipend': '40,000 NGN/month',
            'status': 'open',
        },
        {
            'company': webdev,
            'title': 'Full Stack Developer Intern',
            'description': 'Build complete web applications from scratch with modern technologies.',
            'requirements': 'JavaScript, Node.js, React, MongoDB',
            'location': 'Yaba, Lagos',
            'state': 'Lagos',
            'slots': 3,
            'duration_months': 6,
            'stipend': '60,000 NGN/month',
            'status': 'open',
        },
    ]

    placements = {}
    for p_data in placements_data:
        placement, p_created = Placement.objects.get_or_create(
            company=p_data['company'],
            title=p_data['title'],
            defaults=p_data
        )
        if p_created:
            print(f"  ✓ Placement '{p_data['title']}' created ({p_data['company'].company_name})")
        else:
            print(f"  ✓ Placement '{p_data['title']}' verified ({p_data['company'].company_name})")
        placements[p_data['title']] = placement

    # 5. Create Demonstration Applications, Tracking & Messages
    print("\n[6/6] Provisioning Applications, Logbooks & Messaging Threads...")
    john = students['john_doe']
    jane = students['jane_smith']
    mike = students['mike_ade']

    frontend_placement = placements['Frontend Developer Intern']
    backend_placement = placements['Backend Developer Intern']
    data_placement = placements['Data Analyst Intern']

    # 5a. John Doe -> Frontend Developer Intern (Approved + Tracking + Logbook + Messages)
    app1, app1_created = Application.objects.get_or_create(
        student=john,
        placement=frontend_placement,
        defaults={
            'status': 'approved',
            'cover_letter': 'I am highly passionate about frontend engineering and modern web technologies. I have completed several React and Next.js projects.',
            'company_remarks': 'Impressive portfolio and strong technical assessment score.',
            'student_remarks': 'Ready to resume upon institutional clearance.',
        }
    )
    if app1_created:
        ApplicationTimeline.objects.create(
            application=app1,
            status_from='',
            status_to='pending',
            notes='Application formally lodged in the SIWES register.',
            created_by=john.user
        )
        ApplicationTimeline.objects.create(
            application=app1,
            status_from='pending',
            status_to='interview',
            notes='Candidate invited for technical interview.',
            created_by=techcorp.user
        )
        ApplicationTimeline.objects.create(
            application=app1,
            status_from='interview',
            status_to='approved',
            notes='Candidate approved for 6-month placement opening.',
            created_by=techcorp.user
        )
        print("  ✓ Application (Approved) created: John Doe -> Frontend Developer Intern")

    # Tracking & Weekly Logbook Reports for John Doe
    tracking1, t1_created = Tracking.objects.get_or_create(
        application=app1,
        student=john,
        defaults={
            'status': 'in_progress',
            'supervisor_name': 'Engr. Babatunde Alabi',
            'supervisor_email': 'babatunde@techcorp.com',
            'start_date': timezone.now().date(),
        }
    )
    if t1_created or tracking1.reports.count() == 0:
        ProgressReport.objects.get_or_create(
            tracking=tracking1,
            week_number=1,
            defaults={
                'report_text': 'Orientation week: configured developer environment, reviewed repository contribution guidelines, and cloned frontend repository.',
                'challenges': 'Understanding the complex nested state management architecture.',
                'skills_learned': 'Next.js App Router, Tailwind CSS v4, Git branching strategies.',
                'supervisor_remarks': 'Good enthusiasm, rapid setup, and punctual onboarding attendance.',
                'is_reviewed': True,
            }
        )
        ProgressReport.objects.get_or_create(
            tracking=tracking1,
            week_number=2,
            defaults={
                'report_text': 'Implemented candidate profile ledger cards and integrated JWT authentication refresh interceptor.',
                'challenges': 'Handling asynchronous token refresh race conditions on intermittent connections.',
                'skills_learned': 'Axios interceptors, React 19 hooks, REST API consumption.',
                'supervisor_remarks': 'Clean code structure and excellent communication during team standups.',
                'is_reviewed': True,
            }
        )
        print("  ✓ Tracking & Weekly Logbook Reports created for John Doe")

    # Messaging thread for App 1
    conv1, c1_created = Conversation.objects.get_or_create(application=app1)
    if c1_created or conv1.messages.count() == 0:
        Message.objects.get_or_create(
            conversation=conv1,
            sender=techcorp.user,
            content='Welcome to Tech Corp Nigeria, John! Please review the SIWES guidelines and report to the IT division on Monday.',
            message_type='standard',
            defaults={'is_read': True}
        )
        Message.objects.get_or_create(
            conversation=conv1,
            sender=john.user,
            content='Thank you very much, sir! I have reviewed the guidelines and look forward to resuming my duties.',
            message_type='standard',
            defaults={'is_read': True}
        )
        print("  ✓ Messaging conversation thread created for Tech Corp <-> John Doe")

    # 5b. Jane Smith -> Backend Developer Intern (Interview Scheduled)
    app2, app2_created = Application.objects.get_or_create(
        student=jane,
        placement=backend_placement,
        defaults={
            'status': 'interview',
            'cover_letter': 'Experienced with Python, Django ORM, and PostgreSQL database optimizations.',
            'company_remarks': 'Strong academic background and database credentials.',
            'interview_date': timezone.now() + timezone.timedelta(days=3),
            'interview_location': 'Tech Corp HQ, Victoria Island (Boardroom A)',
        }
    )
    if app2_created:
        ApplicationTimeline.objects.create(
            application=app2,
            status_from='',
            status_to='pending',
            notes='Application lodged.',
            created_by=jane.user
        )
        ApplicationTimeline.objects.create(
            application=app2,
            status_from='pending',
            status_to='interview',
            notes='Technical interview scheduled for Boardroom A.',
            created_by=techcorp.user
        )
        conv2, _ = Conversation.objects.get_or_create(application=app2)
        Message.objects.get_or_create(
            conversation=conv2,
            sender=techcorp.user,
            content='Hello Jane, your technical interview has been scheduled for Boardroom A. Please bring your valid student ID card.',
            message_type='interview_notice',
            defaults={'is_read': False}
        )
        print("  ✓ Application (Interview Scheduled) created: Jane Smith -> Backend Developer Intern")

    # 5c. Mike Ade -> Data Analyst Intern (Pending Review)
    app3, app3_created = Application.objects.get_or_create(
        student=mike,
        placement=data_placement,
        defaults={
            'status': 'pending',
            'cover_letter': 'Eager to apply data analysis skills with Pandas, SQL, and Power BI dashboards.',
        }
    )
    if app3_created:
        ApplicationTimeline.objects.create(
            application=app3,
            status_from='',
            status_to='pending',
            notes='Application formally lodged in the register.',
            created_by=mike.user
        )
        Conversation.objects.get_or_create(application=app3)
        print("  ✓ Application (Pending) created: Mike Ade -> Data Analyst Intern")

    print("\n" + "=" * 60)
    print("Demo Data Creation Completed Successfully!")
    print("=" * 60)
    print("\nDemonstration Login Credentials:")
    print("-" * 45)
    print("Coordinators / Superusers:")
    print("  • Username: coordinator  | Password: Coord123!")
    print("  • Username: admin        | Password: admin123")
    print("\nStudents (Password: Student123!):")
    print("  • john_doe   (CSC/2020/001 - Approved, Logbook Active)")
    print("  • jane_smith (CSC/2020/002 - Interview Scheduled)")
    print("  • mike_ade   (ENG/2020/001 - Pending Review)")
    print("\nEmployers (Password: Company123!):")
    print("  • techcorp   (Tech Corp Nigeria)")
    print("  • datasys    (Data Systems Ltd)")
    print("  • webdev     (WebDev Solutions)")
    print("=" * 60)


if __name__ == '__main__':
    create_demo_data()