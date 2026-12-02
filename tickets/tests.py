from rest_framework.test import APITestCase
from rest_framework.authtoken.models import  Token
from accounts.models import User
from tickets.models import Ticket
from rest_framework import status
from sprints.models import Sprint
from datetime import timedelta
from django.urls import reverse
from django.utils import timezone
from django.test import override_settings

@override_settings(SECURE_SSL_REDIRECT=False) #override disabled HTTPS
class TicketTests(APITestCase):
    """
    Test ticket CRUD, authorization, filtering, validation and pagination.
    """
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

        self.sprint = Sprint.objects.create(
            name='Sprint 1', start_date='2026-01-01', end_date='2026-01-14',
            created_by=self.admin
        )
        self.ticket = Ticket.objects.create(
            title='Fix login', description='Fix login bug',
            assignee=self.employee1, creator=self.admin, estimation=5,
            priority=Ticket.Priority.HIGH, sprint=self.sprint
        )
        self.backlog_ticket = Ticket.objects.create(
            title='Write documentation', description='Update README',
            assignee=self.employee2, creator=self.admin, estimation=2,
            priority=Ticket.Priority.LOW
        )
        self.data = {
            'title': 'New ticket', 'description': 'Test description',
            'assignee': self.employee1.pk, 'estimation': 3,
            'priority': Ticket.Priority.MEDIUM, 'sprint': None,
        }
        self.list_url = reverse('ticket-list')
        self.detail_url = reverse('ticket-detail', args=[self.ticket.pk])

    #Test 1: Admin can create a ticket without a sprint.
    def test_create_ticket(self):
        response = self.client.post(self.list_url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        ticket = Ticket.objects.get(pk=response.data['id'])
        self.assertEqual(ticket.title, self.data['title'])
        self.assertEqual(ticket.creator, self.admin)
        self.assertEqual(ticket.assignee, self.employee1)
        self.assertIsNone(ticket.sprint)

    #Test 2: Admin can retrieve all tickets.
    def test_list_tickets(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 2)
        self.assertEqual(
            {item['id'] for item in response.data['results']},
            {self.ticket.pk, self.backlog_ticket.pk},
        )

    #Test 3: Admin can retrieve one ticket.
    def test_retrieve_ticket(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.ticket.pk)

    #Test 4: Admin can update a ticket.
    def test_update_ticket(self):
        response = self.client.patch(self.detail_url, {'estimation': 8}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.estimation, 8)

    #Test 5: Admin can delete a ticket.
    def test_delete_ticket(self):
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Ticket.objects.filter(pk=self.ticket.pk).exists())

    #Test 6: Invalid fields return 400 and do not create tickets.
    def test_invalid_ticket_fields(self):
        invalid_fields = {
            'title': '', 'assignee': -1, 'estimation': -1,
            'priority': 'INVALID', 'sprint': -1,
        }
        for field, value in invalid_fields.items():
            with self.subTest(field=field):
                data = {**self.data, field: value}
                response = self.client.post(self.list_url, data, format='json')
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn(field, response.data)
        self.assertEqual(Ticket.objects.count(), 2)

    #Test 7: Clients cannot choose or change the ticket creator.
    def test_creator_is_read_only(self):
        data = {**self.data, 'creator': self.employee2.pk}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Ticket.objects.get(pk=response.data['id']).creator, self.admin)
        response = self.client.patch(
            self.detail_url, {'creator': self.employee2.pk}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.creator, self.admin)

    #Test 8: Employee can only list and retrieve their own tickets.
    def test_employee_ticket_visibility(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.employee_token.key}')
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item['id'] for item in response.data['results']], [self.ticket.pk])
        self.assertEqual(self.client.get(self.detail_url).status_code, status.HTTP_200_OK)
        other_url = reverse('ticket-detail', args=[self.backlog_ticket.pk])
        self.assertEqual(self.client.get(other_url).status_code, status.HTTP_404_NOT_FOUND)

    #Test 9: Employee cannot create, update or delete tickets.
    def test_employee_cannot_modify_tickets(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.employee_token.key}')
        self.assertEqual(
            self.client.post(self.list_url, self.data, format='json').status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.patch(self.detail_url, {'estimation': 9}, format='json').status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(self.client.delete(self.detail_url).status_code, status.HTTP_403_FORBIDDEN)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.estimation, 5)
        self.assertEqual(Ticket.objects.count(), 2)

    #Test 10: Unauthenticated requests are rejected.
    def test_authentication_required(self):
        self.client.credentials()
        self.assertEqual(self.client.get(self.list_url).status_code, status.HTTP_401_UNAUTHORIZED)

    #Test 11: Backlog contains only tickets without a sprint.
    def test_backlog(self):
        response = self.client.get(reverse('ticket-backlog'), {'page_size': 1})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual([item['id'] for item in response.data['results']], [self.backlog_ticket.pk])

    #Test 12: Employee can only see their own backlog tickets.
    def test_employee_backlog(self):
        Ticket.objects.filter(pk=self.ticket.pk).update(sprint=None)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.employee_token.key}')
        response = self.client.get(reverse('ticket-backlog'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item['id'] for item in response.data['results']], [self.ticket.pk])

    #Test 13: Admin can request another user's tickets; employee cannot.
    def test_user_ticket_list(self):
        url = reverse('user-tickets', kwargs={'user_id': self.employee2.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item['id'] for item in response.data['results']], [self.backlog_ticket.pk])
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.employee_token.key}')
        self.assertEqual(self.client.get(url).status_code, status.HTTP_403_FORBIDDEN)
        own_url = reverse('user-tickets', kwargs={'user_id': self.employee1.pk})
        response = self.client.get(own_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item['id'] for item in response.data['results']], [self.ticket.pk])

    #Test 14: Filter tickets using title, priority, assignee and sprint.
    def test_ticket_filters(self):
        for params in (
                {'title': 'LOGIN'}, {'priority': Ticket.Priority.HIGH},
                {'assignee': self.employee1.pk}, {'sprint': self.sprint.pk},
        ):
            with self.subTest(params=params):
                response = self.client.get(self.list_url, params)
                self.assertEqual(response.status_code, status.HTTP_200_OK)
                self.assertEqual([item['id'] for item in response.data['results']], [self.ticket.pk])

    #Test 15: Filter by creation and modification dates.
    def test_ticket_date_filters(self):
        now = timezone.now()
        old = now - timedelta(days=10)
        Ticket.objects.filter(pk=self.ticket.pk).update(created_at=old, updated_at=old)
        Ticket.objects.filter(pk=self.backlog_ticket.pk).update(created_at=now, updated_at=now)
        today = timezone.localtime(now).date().isoformat()
        for field in ('created_at', 'updated_at'):
            with self.subTest(field=field):
                response = self.client.get(self.list_url, {
                    f'{field}_after': today, f'{field}_before': today,
                })
                self.assertEqual(response.status_code, status.HTTP_200_OK)
                self.assertEqual([item['id'] for item in response.data['results']], [self.backlog_ticket.pk])


    #Test 16: Filtering by another employee cannot bypass ticket visibility.
    def test_filter_cannot_bypass_permissions(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.employee_token.key}')
        response = self.client.get(self.list_url, {'assignee': self.employee2.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 0)
