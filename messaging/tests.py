import tempfile
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import Student, Company
from placements.models import Placement
from applications.models import Application
from .models import Conversation, Message

User = get_user_model()

class MessagingAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student_user = User.objects.create_user(
            username='msg_student',
            email='msgstudent@uni.edu',
            password='Password123!',
            role='student'
        )
        self.student = Student.objects.create(
            user=self.student_user,
            matric_no='CSC/2026/099',
            department='Computer Science'
        )
        self.company_user = User.objects.create_user(
            username='msg_company',
            email='hr@techfirm.com',
            password='Password123!',
            role='company'
        )
        self.company = Company.objects.create(
            user=self.company_user,
            company_name='TechFirm Ltd',
            industry='Software'
        )
        self.placement = Placement.objects.create(
            company=self.company,
            title='Fullstack Trainee',
            slots=2,
            status='open'
        )
        self.application = Application.objects.create(
            student=self.student,
            placement=self.placement,
            status='under_review'
        )
        self.conversation = Conversation.objects.create(
            application=self.application
        )

    def test_list_conversations_for_student(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.get('/api/messaging/conversations/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['company_name'], 'TechFirm Ltd')

    def test_send_message_as_company(self):
        self.client.force_authenticate(user=self.company_user)
        msg_data = {
            'content': 'We have reviewed your application and would like to schedule an interview.',
            'message_type': 'interview_notice',
        }
        res = self.client.post(f'/api/messaging/{self.application.id}/messages/', msg_data, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Message.objects.filter(conversation=self.conversation).count(), 1)
        msg = Message.objects.first()
        self.assertEqual(msg.message_type, 'interview_notice')
        self.assertFalse(msg.is_read)

    def test_send_message_with_file_attachment(self):
        self.client.force_authenticate(user=self.student_user)
        test_file = SimpleUploadedFile(
            "acceptance_form.pdf",
            b"%PDF-1.4 test dummy content",
            content_type="application/pdf"
        )
        data = {
            'content': 'Attached is my signed acceptance form.',
            'attachment': test_file,
        }
        res = self.client.post(
            f'/api/messaging/{self.application.id}/messages/', 
            data, 
            format='multipart'
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        msg = Message.objects.first()
        self.assertEqual(msg.attachment_name, 'acceptance_form.pdf')
        self.assertGreater(msg.attachment_size, 0)
        self.assertEqual(msg.message_type, 'document')

    def test_unread_count_and_mark_read(self):
        # Company sends message to student
        Message.objects.create(
            conversation=self.conversation,
            sender=self.company_user,
            content='Unread notification message.',
            is_read=False
        )
        self.client.force_authenticate(user=self.student_user)

        # Check unread count
        unread_res = self.client.get('/api/messaging/unread-count/')
        self.assertEqual(unread_res.status_code, status.HTTP_200_OK)
        self.assertEqual(unread_res.data['unread_count'], 1)

        # Mark conversation read
        mark_res = self.client.post(f'/api/messaging/{self.application.id}/mark-read/')
        self.assertEqual(mark_res.status_code, status.HTTP_200_OK)
        self.assertTrue(mark_res.data['marked_read'])

        # Verify unread count is now 0
        unread_res2 = self.client.get('/api/messaging/unread-count/')
        self.assertEqual(unread_res2.data['unread_count'], 0)

    def test_unauthorized_user_cannot_access_thread(self):
        other_user = User.objects.create_user(
            username='other_student',
            email='other@uni.edu',
            password='Password123!',
            role='student'
        )
        Student.objects.create(user=other_user, matric_no='CSC/2026/999')
        self.client.force_authenticate(user=other_user)

        # Attempt to get messages of another application
        res = self.client.get(f'/api/messaging/{self.application.id}/messages/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 0)

        # Attempt to post message in another application
        post_res = self.client.post(f'/api/messaging/{self.application.id}/messages/', {
            'content': 'Intruder message'
        }, format='json')
        self.assertEqual(post_res.status_code, status.HTTP_403_FORBIDDEN)
