from datetime import date
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from accounts.models import User
from sprints.models import Sprint
from tickets.models import Ticket
from django.test import override_settings

@override_settings(SECURE_SSL_REDIRECT=False) #override to disabled HTTPS
class SprintTests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin1",
            password="adminpassword1",
            role=User.Role.ADMIN
        )

        self.employee1 = User.objects.create_user(
            username="employee1",
            password="employeepassword1"
        )

        self.employee2 = User.objects.create_user(
            username='employeepassword2', password='employeepassword2'
        )
        self.admin_token = Token.objects.create(user=self.admin)
        self.employee_token = Token.objects.create(user=self.employee1)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.admin_token.key}')

        self.sprint1 = Sprint.objects.create(
            name='Sprint 1', start_date=date(2026, 1, 1), end_date=date(2026, 1, 14),
            created_by=self.admin
        )
        self.sprint2 = Sprint.objects.create(
            name='Sprint 2', start_date=date(2026, 1, 15), end_date=date(2026, 1, 28),
            created_by=self.admin
        )
        self.ticket = Ticket.objects.create(
            title='Fix login', description='Test', assignee=self.employee1,
            creator=self.admin, estimation=5, priority=Ticket.Priority.HIGH,
            sprint=self.sprint1
        )
        self.other_ticket = Ticket.objects.create(
            title='Update docs', description='Test', assignee=self.employee2,
            creator=self.admin, estimation=2, priority=Ticket.Priority.LOW,
            sprint=self.sprint1
        )
        self.data = {
            'name': 'New sprint', 'description': 'Test sprint',
            'start_date': '2026-02-01', 'end_date': '2026-02-14',
        }
        self.list_url = reverse('sprint-list')
        self.detail_url = reverse('sprint-detail', args=[self.sprint1.pk])
        self.tickets_url = reverse('sprint-tickets', args=[self.sprint1.pk])
        self.close_url = reverse('sprint-close', args=[self.sprint1.pk])

    #Test 1: Admin can create a sprint; creator and status are automatic.
    def test_create_sprint(self):
        response = self.client.post(self.list_url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        sprint = Sprint.objects.get(pk=response.data['id'])
        self.assertEqual(sprint.created_by, self.admin)
        self.assertEqual(sprint.status, Sprint.Status.ACTIVE)

    #Test 2: Admin and employee can list sprints.
    def test_list_sprints(self):
        for token in (self.admin_token, self.employee_token):
            with self.subTest(role=token.user.role):
                self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
                response = self.client.get(self.list_url)
                self.assertEqual(response.status_code, status.HTTP_200_OK)
                self.assertEqual(response.data['count'], 2)

    #Test 3: Admin can retrieve a sprint.
    def test_retrieve_sprint(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.sprint1.pk)

    #Test 4: Admin can update sprint information.
    def test_update_sprint(self):
        response = self.client.patch(self.detail_url, {'name': 'Renamed sprint'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.sprint1.refresh_from_db()
        self.assertEqual(self.sprint1.name, 'Renamed sprint')

    #Test 5: Deleting a sprint preserves its tickets in the backlog.
    def test_delete_sprint(self):
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Sprint.objects.filter(pk=self.sprint1.pk).exists())
        self.ticket.refresh_from_db()
        self.other_ticket.refresh_from_db()
        self.assertIsNone(self.ticket.sprint)
        self.assertIsNone(self.other_ticket.sprint)

    #Test 6: Invalid dates are rejected on creation.
    def test_invalid_sprint_dates(self):
        data = {**self.data, 'end_date': '2026-01-31'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Sprint.objects.count(), 2)

    #Test 7: Partial update must validate dates against existing values.
    def test_invalid_partial_date_update(self):
        response = self.client.patch(self.detail_url, {'end_date': '2025-12-31'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.sprint1.refresh_from_db()
        self.assertEqual(self.sprint1.end_date, date(2026, 1, 14))

    #Test 8: Admin can close a sprint.
    def test_close_sprint(self):
        response = self.client.post(self.close_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.sprint1.refresh_from_db()
        self.assertEqual(self.sprint1.status, Sprint.Status.CLOSED)

    #Test 9: New assignments to a closed sprint are rejected.
    def test_closed_sprint_rejects_new_assignments(self):
        response = self.client.post(self.close_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = {
            'title': 'New ticket', 'description': 'Test',
            'assignee': self.employee1.pk, 'estimation': 3,
            'priority': Ticket.Priority.HIGH, 'sprint': self.sprint1.pk,
        }
        response = self.client.post(reverse('ticket-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('sprint', response.data)
        self.assertEqual(Ticket.objects.count(), 2)

    #Test 10: Existing tickets in a closed sprint remain readable.
    def test_closed_sprint_tickets_remain_readable(self):
        self.assertEqual(self.client.post(self.close_url).status_code, status.HTTP_200_OK)
        response = self.client.get(self.tickets_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 2)

    #Test 11: Employee cannot create, update, close or delete sprints.
    def test_employee_cannot_modify_sprints(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.employee_token.key}')
        self.assertEqual(
            self.client.post(self.list_url, self.data, format='json').status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.patch(self.detail_url, {'name': 'Unauthorized'}, format='json').status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(self.client.post(self.close_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.delete(self.detail_url).status_code, status.HTTP_403_FORBIDDEN)
        self.sprint1.refresh_from_db()
        self.assertEqual(self.sprint1.status, Sprint.Status.ACTIVE)
        self.assertEqual(self.sprint1.name, 'Sprint 1')

    #Test 12: Participants can see all tickets in their sprint.
    def test_employee_can_view_participating_sprint_tickets(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.employee_token.key}')
        response = self.client.get(self.tickets_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            {item['id'] for item in response.data['results']},
            {self.ticket.pk, self.other_ticket.pk},
        )

    #Test 13: Non-participants cannot view another sprint's tickets.
    def test_employee_cannot_view_unrelated_sprint_tickets(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.employee_token.key}')
        url = reverse('sprint-tickets', args=[self.sprint2.pk])
        self.assertEqual(self.client.get(url).status_code, status.HTTP_403_FORBIDDEN)

    #Test 14: Unknown sprint ID returns 404.
    def test_missing_sprint(self):
        url = reverse('sprint-detail', args=[self.sprint2.pk + 1000])
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)
