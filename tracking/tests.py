from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import Student, Company
from placements.models import Placement
from applications.models import Application
from .models import Tracking, ProgressReport

User = get_user_model()

class TrackingAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student_user = User.objects.create_user(
            username='student_trainee',
            email='trainee@uni.edu',
            password='Password123!',
            role='student'
        )
        self.student = Student.objects.create(
            user=self.student_user,
            matric_no='MEE/2026/012',
            department='Mechanical Engineering'
        )
        self.company_user = User.objects.create_user(
            username='plant_employer',
            email='supervisor@plant.com',
            password='Password123!',
            role='company'
        )
        self.company = Company.objects.create(
            user=self.company_user,
            company_name='Industrial Heavy Machinery Ltd',
            industry='Manufacturing'
        )
        self.placement = Placement.objects.create(
            company=self.company,
            title='Turbine Maintenance Trainee',
            slots=1,
            status='open'
        )
        self.application = Application.objects.create(
            student=self.student,
            placement=self.placement,
            status='approved'
        )
        self.tracking = Tracking.objects.create(
            student=self.student,
            application=self.application,
            supervisor_name='Engr. K. Balogun',
            supervisor_email='balogun@plant.com',
            status='in_progress'
        )

    def test_list_tracking_records(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.get('/api/tracking/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data if isinstance(response.data, list) else response.data.get('results', [])
        self.assertEqual(len(results), 1)

    def test_submit_weekly_report(self):
        self.client.force_authenticate(user=self.student_user)
        report_data = {
            'week_number': 1,
            'report_text': 'Conducted diagnostic inspection of steam turbines and calibrated pressure gauges.',
            'challenges': 'High ambient temperature in turbine room.',
            'skills_learned': 'PID calibration and safety lock-out procedures.',
        }
        res = self.client.post(f'/api/tracking/{self.tracking.id}/submit_report/', report_data, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ProgressReport.objects.filter(tracking=self.tracking).count(), 1)
        report = ProgressReport.objects.first()
        self.assertFalse(report.is_reviewed)

    def test_supervisor_review_report(self):
        report = ProgressReport.objects.create(
            tracking=self.tracking,
            week_number=1,
            report_text='Week 1 turbine maintenance work.',
            is_reviewed=False
        )
        self.client.force_authenticate(user=self.company_user)
        res = self.client.post(f'/api/tracking/{self.tracking.id}/review_report/', {
            'report_id': report.id,
            'supervisor_remarks': 'Satisfactory performance and strict adherence to plant safety regulations.'
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        report.refresh_from_db()
        self.assertTrue(report.is_reviewed)
        self.assertEqual(report.supervisor_remarks, 'Satisfactory performance and strict adherence to plant safety regulations.')
