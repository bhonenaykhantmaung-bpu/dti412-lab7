from datetime import date

from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import CustomUser
from internships.models import InternshipRequest, StudentProfile


class InternshipRequestApiTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='student',
            password='test-password',
            email='student@example.com',
        )
        self.profile = StudentProfile.objects.create(
            user=self.user,
            student_id='STU-001',
            gpa='3.50',
            major='Computer Science',
        )
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_invalid_date_range_returns_400(self):
        response = self.client.post('/api/v1/requests/', {
            'student': self.profile.pk,
            'company_name': 'Example Corp',
            'position': 'Developer',
            'start_date': date(2026, 8, 10),
            'end_date': date(2026, 8, 1),
        }, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('end_date', response.data)

    def test_create_and_approve_request(self):
        response = self.client.post('/api/v1/requests/', {
            'student': self.profile.pk,
            'company_name': 'Example Corp',
            'position': 'Developer',
            'start_date': '2026-08-10',
            'end_date': '2026-12-10',
        }, format='json')
        self.assertEqual(response.status_code, 201)

        internship_request = InternshipRequest.objects.get(pk=response.data['id'])
        approve_response = self.client.post(
            f'/api/v1/requests/{internship_request.pk}/approve/'
        )
        self.assertEqual(approve_response.status_code, 200)
        internship_request.refresh_from_db()
        self.assertEqual(internship_request.status, 'APPROVED')
