import os
import django
import sys

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set the Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.models import Student, Company
from placements.models import Placement

User = get_user_model()

def create_demo_data():
    print("Creating demo data...")
    
    # Create coordinator (superuser)
    if not User.objects.filter(username='coordinator').exists():
        coordinator = User.objects.create_user(
            username='coordinator',
            email='coordinator@siwes.edu.ng',
            password='Coord123!',
            role='coordinator',
            first_name='SIWES',
            last_name='Coordinator',
            is_staff=True
        )
        print("✓ Coordinator created (username: coordinator, password: Coord123!)")
    
    # Create students
    students_data = [
        {'username': 'john_doe', 'email': 'john@student.edu.ng', 
         'matric': 'CSC/2020/001', 'dept': 'Computer Science', 'level': '400'},
        {'username': 'jane_smith', 'email': 'jane@student.edu.ng', 
         'matric': 'CSC/2020/002', 'dept': 'Computer Science', 'level': '400'},
        {'username': 'mike_ade', 'email': 'mike@student.edu.ng', 
         'matric': 'ENG/2020/001', 'dept': 'Electrical Engineering', 'level': '400'},
    ]
    
    for data in students_data:
        if not User.objects.filter(username=data['username']).exists():
            user = User.objects.create_user(
                username=data['username'],
                email=data['email'],
                password='Student123!',
                role='student',
                first_name=data['username'].split('_')[0].title(),
                last_name=data['username'].split('_')[1].title()
            )
            student = Student.objects.create(
                user=user,
                matric_no=data['matric'],
                department=data['dept'],
                level=data['level']
            )
            print(f"✓ Student {data['username']} created")
    
    # Create companies
    companies_data = [
        {'username': 'techcorp', 'name': 'Tech Corp Nigeria', 'industry': 'Technology',
         'address': '123 Tech Street, Victoria Island, Lagos'},
        {'username': 'datasys', 'name': 'Data Systems Ltd', 'industry': 'Data Analytics',
         'address': '45 Data Avenue, Ikeja, Lagos'},
        {'username': 'webdev', 'name': 'WebDev Solutions', 'industry': 'Software Development',
         'address': '78 Code Road, Yaba, Lagos'},
    ]
    
    companies = []
    for data in companies_data:
        if not User.objects.filter(username=data['username']).exists():
            user = User.objects.create_user(
                username=data['username'],
                email=f"{data['username']}@company.com",
                password='Company123!',
                role='company',
                first_name=data['name']
            )
            company = Company.objects.create(
                user=user,
                company_name=data['name'],
                industry=data['industry'],
                address=data['address'],
                website=f"https://www.{data['username']}.com"
            )
            companies.append(company)
            print(f"✓ Company {data['name']} created")
    
    # Create placements
    if companies:
        techcorp = Company.objects.get(company_name='Tech Corp Nigeria')
        datasys = Company.objects.get(company_name='Data Systems Ltd')
        webdev = Company.objects.get(company_name='WebDev Solutions')
        
        placements_data = [
            {
                'company': techcorp,
                'title': 'Frontend Developer Intern',
                'description': 'Join our team to build modern web applications using React and Next.js.',
                'requirements': 'HTML, CSS, JavaScript, React',
                'location': 'Lagos',
                'state': 'Lagos',
                'slots': 3,
                'stipend': '50,000 NGN/month'
            },
            {
                'company': techcorp,
                'title': 'Backend Developer Intern',
                'description': 'Work on our Django-based microservices architecture.',
                'requirements': 'Python, Django, PostgreSQL',
                'location': 'Lagos',
                'state': 'Lagos',
                'slots': 2,
                'stipend': '50,000 NGN/month'
            },
            {
                'company': datasys,
                'title': 'Data Analyst Intern',
                'description': 'Analyze large datasets and create actionable insights.',
                'requirements': 'Python, SQL, Excel, Power BI',
                'location': 'Lagos',
                'state': 'Lagos',
                'slots': 4,
                'stipend': '40,000 NGN/month'
            },
            {
                'company': webdev,
                'title': 'Full Stack Developer Intern',
                'description': 'Build complete web applications from scratch with modern technologies.',
                'requirements': 'JavaScript, Node.js, React, MongoDB',
                'location': 'Lagos',
                'state': 'Lagos',
                'slots': 3,
                'stipend': '60,000 NGN/month'
            },
        ]
        
        for data in placements_data:
            if not Placement.objects.filter(title=data['title']).exists():
                Placement.objects.create(**data)
                print(f"✓ Placement '{data['title']}' created")
    
    print("\n" + "="*50)
    print("Demo Data Creation Complete!")
    print("="*50)
    print("\nLogin Credentials:")
    print("-"*30)
    print("Coordinator:")
    print("  Username: coordinator")
    print("  Password: Coord123!")
    print("\nStudents (Password: Student123!):")
    print("  - john_doe")
    print("  - jane_smith")
    print("  - mike_ade")
    print("\nCompanies (Password: Company123!):")
    print("  - techcorp")
    print("  - datasys")
    print("  - webdev")
    print("="*50)

if __name__ == '__main__':
    create_demo_data()