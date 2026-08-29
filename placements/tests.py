from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import Company, Student
from .models import Placement

User = get_user_model()

class PlacementsAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.company_user = User.objects.create_user(
            username='tech_employer',
            email='employer@techcorp.com',
            password='Password123!',
            role='company'
        )
        self.company = Company.objects.create(
            user=self.company_user,
            company_name='TechCorp Systems',
            industry='Software & Cloud'
        )
        self.student_user = User.objects.create_user(
            username='student_user',
            email='student@uni.edu',
            password='Password123!',
            role='student'
        )
        self.student = Student.objects.create(
            user=self.student_user,
            matric_no='ENG/2026/100',
            department='Computer Engineering'
        )
        self.placement = Placement.objects.create(
            company=self.company,
            title='Backend Software Trainee',
            description='Hands-on training with Python, Django, REST APIs and PostgreSQL.',
            requirements='Python basics, Git, Linux knowledge.',
            location='Victoria Island',
            state='Lagos',
            slots=3,
            duration_months=6,
            stipend='60,000 NGN/month',
            status='open'
        )

    def test_list_placements_unauthenticated(self):
        response = self.client.get('/api/placements/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Check pagination or list
        results = response.data.get('results', response.data)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['title'], 'Backend Software Trainee')

    def test_create_placement_as_company(self):
        self.client.force_authenticate(user=self.company_user)
        new_data = {
            'title': 'Frontend UI/UX Intern',
            'description': 'React, Next.js, and CSS styling.',
            'requirements': 'HTML, JavaScript, Tailwind.',
            'location': 'Yaba',
            'state': 'Lagos',
            'slots': 2,
            'duration_months': 3,
            'stipend': '45,000 NGN',
        }
        response = self.client.post('/api/placements/', new_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Placement.objects.count(), 2)

    def test_student_cannot_create_placement(self):
        self.client.force_authenticate(user=self.student_user)
        new_data = {
            'title': 'Unauthorized Role Creation',
            'description': 'Should be denied.',
            'location': 'Lagos',
            'state': 'Lagos',
            'slots': 1,
        }
        response = self.client.post('/api/placements/', new_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
