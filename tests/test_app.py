import sys
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1] / 'Pole Market'
sys.path.insert(0, str(PROJECT_DIR))
from app import app


class SecurityAndRoutesTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def authenticate_as_user(self):
        with self.client.session_transaction() as session:
            session.update({
                'user_id': 1,
                'username': 'ard',
                'role': 'both',
                'company_name': 'ooodfgh',
                'csrf_token': 'test-csrf',
            })

    def test_public_catalog_and_product_are_available(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/product/5').status_code, 200)

    def test_messages_are_visible_only_to_chat_participants(self):
        self.authenticate_as_user()
        self.assertEqual(self.client.get('/api/messages/4').status_code, 200)
        self.assertEqual(self.client.get('/api/messages/999').status_code, 403)

    def test_chats_page_and_unread_counter_are_available(self):
        self.authenticate_as_user()
        self.assertEqual(self.client.get('/chats').status_code, 200)
        response = self.client.get('/api/unread-messages-count')
        self.assertEqual(response.status_code, 200)
        self.assertIn('count', response.get_json())

    def test_registration_does_not_require_contact_fields(self):
        response = self.client.get('/register')
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b'name="phone"', response.data)
        self.assertNotIn(b'name="email"', response.data)

    def test_admin_can_view_any_chat_and_user_page(self):
        with self.client.session_transaction() as session:
            session.update({'user_id': 3, 'username': 'qwer', 'role': 'admin', 'company_name': 'Администратор', 'csrf_token': 'test-csrf'})
        self.assertEqual(self.client.get('/admin/user/1').status_code, 200)
        self.assertEqual(self.client.get('/chat/4').status_code, 200)
        self.assertEqual(self.client.get('/api/messages/4').status_code, 200)

    def test_post_without_csrf_is_rejected(self):
        self.authenticate_as_user()
        response = self.client.post('/api/messages/4', json={'text': 'test'})
        self.assertEqual(response.status_code, 400)


if __name__ == '__main__':
    unittest.main()
