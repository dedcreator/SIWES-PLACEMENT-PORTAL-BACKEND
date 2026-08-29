from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from .models import Student, Company, NotificationPreference

User = get_user_model()

class AccountsAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student_user = User.objects.create_user(
            username='student_test',
            email='student@example.com',
            password='Password123!',
            role='student'
        )
        self.student_profile = Student.objects.create(
            user=self.student_user,
            matric_no='CSC/2026/001',
            department='Computer Science',
            level='400'
        )
        self.company_user = User.objects.create_user(
            username='company_test',
            email='company@example.com',
            password='Password123!',
            role='company'
        )
        self.company_profile = Company.objects.create(
            user=self.company_user,
            company_name='Test Technologies Ltd',
            industry='Technology',
            address='12 Innovation Way, Lagos'
        )

    def test_student_registration(self):
        data = {
            'username': 'new_student',
            'email': 'newstudent@example.com',
            'password': 'StrongPassword123!',
            'role': 'student',
            'first_name': 'Test',
            'last_name': 'Student',
            'matric_no': 'ENG/2026/042',
            'department': 'Electrical Engineering',
            'level': '400',
        }
        response = self.client.post('/api/auth/register/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertTrue(User.objects.filter(username='new_student').exists())
        self.assertTrue(Student.objects.filter(matric_no='ENG/2026/042').exists())

    def test_company_registration(self):
        data = {
            'username': 'new_company',
            'email': 'newcompany@example.com',
            'password': 'StrongPassword123!',
            'role': 'company',
            'company_name': 'Apex Engineering Corp',
            'industry': 'Mechanical',
            'address': 'Plot 4, Industrial Zone, Port Harcourt',
        }
        response = self.client.post('/api/auth/register/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertTrue(Company.objects.filter(company_name='Apex Engineering Corp').exists())

    def test_user_login(self):
        response = self.client.post('/api/auth/login/', {
            'username': 'student_test',
            'password': 'Password123!',
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_get_and_update_profile(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.get('/api/auth/profile/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'student_test')
        self.assertEqual(response.data['student_profile']['matric_no'], 'CSC/2026/001')

        # Update profile
        update_data = {
            'first_name': 'UpdatedFirst',
            'last_name': 'UpdatedLast',
            'phone': '+2348011223344',
            'department': 'Software Engineering',
        }
        update_res = self.client.put('/api/auth/profile/', update_data, format='json')
        self.assertEqual(update_res.status_code, status.HTTP_200_OK)
        self.student_user.refresh_from_db()
        self.assertEqual(self.student_user.first_name, 'UpdatedFirst')

    def test_notification_settings_toggle(self):
        self.client.force_authenticate(user=self.company_user)
        res = self.client.get('/api/auth/notification-settings/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertTrue(res.data['email_new_messages'])

        # Toggle preference off
        patch_res = self.client.patch('/api/auth/notification-settings/', {
            'email_new_messages': False,
        }, format='json')
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        pref = NotificationPreference.objects.get(user=self.company_user)
        self.assertFalse(pref.email_new_messages)
