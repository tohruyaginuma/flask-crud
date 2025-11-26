import unittest
import json
import os
from main import app, db, User, Author, Book, Borrow

class LibraryTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app = app.test_client()
        with app.app_context():
            db.create_all()

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def test_author_crud(self):
        # Create Author
        response = self.app.post('/authors', json={'name': 'J.K. Rowling'})
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['name'], 'J.K. Rowling')
        author_id = data['id']

        # Get Authors
        response = self.app.get('/authors')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data), 1)

    def test_book_crud(self):
        # Create Author first
        response = self.app.post('/authors', json={'name': 'George Orwell'})
        author_id = json.loads(response.data)['id']

        # Create Book
        response = self.app.post('/books', json={'title': '1984', 'author_id': author_id})
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['title'], '1984')
        book_id = data['id']

        # Get Books
        response = self.app.get('/books')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data), 1)

        # Get Books by Author
        response = self.app.get(f'/books/author/{author_id}')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data), 1)

        # Delete Book
        response = self.app.delete(f'/books/{book_id}')
        self.assertEqual(response.status_code, 200)
        
        # Verify Deletion
        response = self.app.get('/books')
        data = json.loads(response.data)
        self.assertEqual(len(data), 0)

    def test_user_crud(self):
        # Create User
        response = self.app.post('/users', json={'name': 'John Doe', 'email': 'john@example.com'})
        self.assertEqual(response.status_code, 201)
        user_id = json.loads(response.data)['id']

        # Get Users
        response = self.app.get('/users')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data), 1)

        # Get User by ID
        response = self.app.get(f'/users/{user_id}')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['name'], 'John Doe')

        # Update User
        response = self.app.put(f'/users/{user_id}', json={'name': 'Jane Doe'})
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['name'], 'Jane Doe')

        # Delete User
        response = self.app.delete(f'/users/{user_id}')
        self.assertEqual(response.status_code, 200)

    def test_borrow_flow(self):
        # Setup: Create User, Author, Book
        u_resp = self.app.post('/users', json={'name': 'Alice', 'email': 'alice@example.com'})
        user_id = json.loads(u_resp.data)['id']
        
        a_resp = self.app.post('/authors', json={'name': 'Tolkien'})
        author_id = json.loads(a_resp.data)['id']
        
        b_resp = self.app.post('/books', json={'title': 'The Hobbit', 'author_id': author_id})
        book_id = json.loads(b_resp.data)['id']

        # Borrow Book
        response = self.app.post('/borrow', json={'user_id': user_id, 'book_id': book_id})
        self.assertEqual(response.status_code, 201)

        # Get User Borrowed Books
        response = self.app.get(f'/users/{user_id}/borrowed')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['book_id'], book_id)

        # Get Book Borrowers
        response = self.app.get(f'/books/{book_id}/borrowers')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['name'], 'Alice')

if __name__ == '__main__':
    unittest.main()
