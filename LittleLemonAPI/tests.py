from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User, Group, Permission
from rest_framework.authtoken.models import Token
from .models import Category

class CategoryTest(APITestCase):
    def setUp(self):
        self.customer = User.objects.create_user(
            username='customer1',
            password='TestPassword123'
        )

        self.customer_token = Token.objects.create(
            user = self.customer
        )
        
        self.manager = User.objects.create_user(
            username='manager1',
            password='TestPassword123'
        )

        self.manager_group = Group.objects.create(name='Manager')

        category_permission = Permission.objects.get(
            codename='add_category',
            content_type__app_label='LittleLemonAPI'
        )
        self.manager_group.permissions.add(category_permission)
        self.manager.groups.add(self.manager_group)
        self.manager_token = Token.objects.create(
            user=self.manager
        )

        self.delivery = User.objects.create_user(
            username='delivery1',
            password='TestPassword123'
        )
        self.delivery_group = Group.objects.create(name='Delivery Crew')
        self.delivery.groups.add(self.delivery_group)
        self.delivery_token = Token.objects.create(
            user=self.delivery
        )



    def authenticate(self, token):
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Token {token.key}'
        )

    def test_unauthenticated_user_cannot_list_categories(self):
        response = self.client.get('/api/categories')

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
    
    def test_authenticated_users_can_list_categories(self):
        tokens = [
            self.customer_token,
            self.delivery_token,
            self.manager_token
        ]

        for token in tokens:
            with self.subTest(user=token.user.username):
                self.authenticate(token)

                response = self.client.get('/api/categories')

                self.assertEqual(
                    response.status_code,
                    status.HTTP_200_OK
                )

    def test_unauthorized_roles_cannot_create_categories(self):
        tokens = [
            self.customer_token,
            self.delivery_token
        ]

        data={
            'slug': 'desserts',
            'title': 'Desserts'
        }

        for token in tokens:
            with self.subTest(user=token.user.username):
                self.authenticate(token)

                response = self.client.post(
                    '/api/categories',
                    data,
                    format='json'
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_403_FORBIDDEN
                )

                self.assertFalse(
                    Category.objects.filter(slug='desserts').exists()
                )

    def test_unauthenticated_user_cannot_create_categories(self):
        data={
            'slug': 'desserts',
            'title': 'Desserts'
        }
        response = self.client.post(
            '/api/categories',
            data,
            format = 'json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

        self.assertFalse(
            Category.objects.filter(slug='desserts').exists()
        )

    def test_manager_can_create_categories(self):
        self.authenticate(self.manager_token)

        data={
            'slug': 'desserts',
            'title': 'Desserts'
        }

        response = self.client.post(
            '/api/categories',
            data,
            format = 'json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED 
        )
        self.assertTrue(
            Category.objects.filter(slug='desserts').exists()
        )

    def test_manager_cannot_create_invalid_category(self):
        self.authenticate(self.manager_token)
        
        data={
            'slug': 'desserts'
        }
        
        response = self.client.post(
            '/api/categories',
            data,
            format = 'json'
        )
        
        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
        self.assertFalse(
            Category.objects.filter(slug='desserts').exists()
        )

    