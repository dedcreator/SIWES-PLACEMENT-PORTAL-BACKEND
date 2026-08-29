from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import Student, Company
from placements.models import Placement
from .models import Application, ApplicationTimeline
from tracking.models import Tracking
from messaging.models import Conversation

User = get_user_model()

class ApplicationsAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student_user = User.objects.create_user(
            username='student_applicant',
            email='applicant@uni.edu',
            password='Password123!',
            role='student'
        )
        self.student = Student.objects.create(
            user=self.student_user,
            matric_no='CSC/2026/088',
            department='Computer Science'
        )
        self.company_user = User.objects.create_user(
            username='host_org',
            email='recruiter@host.com',
            password='Password123!',
            role='company'
        )
        self.company = Company.objects.create(
            user=self.company_user,
            company_name='Enterprise Networks PLC',
            industry='Telecommunications'
        )
        self.placement = Placement.objects.create(
            company=self.company,
            title='Network Operations Trainee',
            description='Cisco routing, switching, fiber networks and monitoring.',
            slots=2,
            status='open'
        )

    def test_lodge_application(self):
        self.client.force_authenticate(user=self.student_user)
        data = {
            'placement': self.placement.id,
            'cover_letter': 'I am deeply interested in network engineering and have completed CCNA coursework.',
        }
        response = self.client.post('/api/applications/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Application.objects.count(), 1)
        app = Application.objects.first()
        self.assertEqual(app.status, 'pending')
        # Check automatic conversation creation
        self.assertTrue(Conversation.objects.filter(application=app).exists())
        # Check timeline creation
        self.assertTrue(ApplicationTimeline.objects.filter(application=app).exists())

    def test_company_status_workflow(self):
        app = Application.objects.create(
            student=self.student,
            placement=self.placement,
            cover_letter='Application personal statement for testing status flow.',
            status='pending'
        )
        self.client.force_authenticate(user=self.company_user)

        # 1. Under review
        res1 = self.client.post(f'/api/applications/{app.id}/update_status/', {
            'status': 'under_review',
            'notes': 'Candidate file under technical evaluation.'
        }, format='json')
        self.assertEqual(res1.status_code, status.HTTP_200_OK)
        app.refresh_from_db()
        self.assertEqual(app.status, 'under_review')

        # 2. Schedule interview
        res2 = self.client.post(f'/api/applications/{app.id}/update_status/', {
            'status': 'interview',
            'interview_date': '2026-09-10T10:00:00Z',
            'interview_location': 'https://meet.google.com/siwes-test-room',
            'notes': 'Technical screening interview.'
        }, format='json')
        self.assertEqual(res2.status_code, status.HTTP_200_OK)
        app.refresh_from_db()
        self.assertEqual(app.status, 'interview')
        self.assertIsNotNone(app.interview_date)

        # 3. Approve and Place (should create Tracking record)
        res3 = self.client.post(f'/api/applications/{app.id}/update_status/', {
            'status': 'approved',
            'notes': 'Offer confirmed.'
        }, format='json')
        self.assertEqual(res3.status_code, status.HTTP_200_OK)
        app.refresh_from_db()
        self.assertEqual(app.status, 'approved')
        # Verify Tracking docket creation
        self.assertTrue(Tracking.objects.filter(application=app).exists())

    def test_student_withdraw_application(self):
        app = Application.objects.create(
            student=self.student,
            placement=self.placement,
            cover_letter='Candidate cover letter.',
            status='pending'
        )
        self.client.force_authenticate(user=self.student_user)
        res = self.client.post(f'/api/applications/{app.id}/withdraw/', {
            'notes': 'Accepted another placement.'
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        app.refresh_from_db()
        self.assertEqual(app.status, 'withdrawn')
