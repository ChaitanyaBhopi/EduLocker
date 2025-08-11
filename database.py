import bcrypt
import psycopg2
import os

from nicegui import ui
import string
import random
from psycopg2 import sql

class Database:
    def __init__(self):
        self.conn = psycopg2.connect(
            dbname="edulocker_db",
            user="postgres",
            password="avengers27",
            host="localhost",
            port="5432"
        )
        self.cursor = self.conn.cursor()
        self.setup_tables()

    def setup_tables(self):
        create_tables_query = """
        
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            name TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT CHECK (role IN ('admin', 'student')) NOT NULL,
            signed_up BOOLEAN DEFAULT FALSE
        );
        
        CREATE TABLE IF NOT EXISTS vaults (
            id SERIAL PRIMARY KEY,
            name TEXT UNIQUE NOT NULL,
            owner_id INT REFERENCES users(id) ON DELETE CASCADE,
            type TEXT CHECK (type IN ('shared', 'personal')) NOT NULL,
            unique_code TEXT UNIQUE,
            vault_password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS vault_members (
            id SERIAL PRIMARY KEY,
            vault_id INT REFERENCES vaults(id) ON DELETE CASCADE,
            user_id INT REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS categories (
            id SERIAL PRIMARY KEY,
            vault_id INT REFERENCES vaults(id) ON DELETE CASCADE,
            name TEXT NOT NULL,
            description TEXT,
            due_date DATE,
            created_date DATE   
        );
        
        CREATE TABLE IF NOT EXISTS files (
            id SERIAL PRIMARY KEY,
            category_id INT REFERENCES categories(id) ON DELETE CASCADE,
            uploader_id INT REFERENCES users(id) ON DELETE CASCADE,
            filename TEXT NOT NULL,
            file_data BYTEA NOT NULL,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT CHECK (status IN ('pending', 'submitted-not approved', 'approved')) DEFAULT 'pending'
        );
        
        CREATE TABLE IF NOT EXISTS forms (
            id SERIAL PRIMARY KEY,
            title TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            form_url TEXT NOT NULL,
            created_by INTEGER NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id),
            FOREIGN KEY (created_by) REFERENCES users(id)
        );
        """
        self.cursor.execute(create_tables_query)
        self.conn.commit()

    def execute_query(self, query, params=None, fetch=False):
        self.cursor.execute(query, params or ())
        if fetch:
            return self.cursor.fetchall()
        self.conn.commit()

    def get_user_id(self, name):
        """Fetches the user_id from the database using the user's name."""
        query = "SELECT id FROM users WHERE name = %s"
        result = self.execute_query(query, (name,), fetch=True)
        return result[0][0] if result else None

    def create_vault(self, vault_name, owner_id, vault_type,vault_password):
        """Creates a vault and generates a unique join code (if shared)."""
        unique_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6)) if vault_type == "shared" else None
        hashed_password = bcrypt.hashpw(vault_password.encode(), bcrypt.gensalt()).decode() if vault_password else None
        query = """
        INSERT INTO vaults (name, owner_id, type, unique_code, vault_password)
        VALUES (%s, %s, %s, %s, %s) RETURNING id
        """
        self.execute_query(query, (vault_name, owner_id, vault_type, unique_code, hashed_password))

    def create_category(self, vault_name, category_name, description, due_date,created_date):
        """Inserts a new category inside a vault."""
        self.cursor.execute("SELECT id FROM vaults WHERE name = %s", (vault_name,))
        vault_id = self.cursor.fetchone()
        if vault_id:
            query = "INSERT INTO categories (vault_id, name, description, due_date, created_date) VALUES (%s, %s, %s, %s, %s)"
            self.execute_query(query, (vault_id[0], category_name, description, due_date,created_date))

    def upload_file(self, category_name, user_id, filename, file_data):
        """Uploads a file to the database using user_id instead of name."""
        self.cursor.execute("SELECT id FROM categories WHERE name = %s", (category_name,))
        category_id = self.cursor.fetchone()

        if category_id:
            query = """
            INSERT INTO files (category_id, uploader_id, filename, file_data, status)
            VALUES (%s, %s, %s, %s, 'submitted-not approved')
            """
            self.execute_query(query, (category_id[0], user_id, filename, file_data))
            return True
        return False

    def get_vaults(self, user_id, vault_type):
        """Fetch vaults based on user role and access."""
        if vault_type == "shared":
            query = """
            SELECT name FROM vaults
            WHERE type = 'shared' AND (owner_id = %s OR id IN (SELECT vault_id FROM vault_members WHERE user_id = %s))
            """
            return [row[0] for row in self.execute_query(query, (user_id, user_id), fetch=True)]
        else:  # Personal vaults
            query = "SELECT name FROM vaults WHERE type = 'personal' AND owner_id = %s"
            return [row[0] for row in self.execute_query(query, (user_id,), fetch=True)]

    def join_vault(self, user_id, unique_code):
        """Allows a student to join a shared vault using a unique code."""
        query = "SELECT id FROM vaults WHERE unique_code = %s AND type = 'shared'"
        vault = self.execute_query(query, (unique_code,), fetch=True)

        if vault:
            vault_id = vault[0][0]
            self.execute_query("INSERT INTO vault_members (vault_id, user_id) VALUES (%s, %s)", (vault_id, user_id))
            return True
        return False

    def get_categories(self, vault_id):
        """Fetch categories inside a specific vault."""
        query = "SELECT name FROM categories WHERE vault_id = %s"
        return [row[0] for row in self.execute_query(query, (vault_id,), fetch=True)]

    def get_vault_code(self, vault_name):
        """Fetches the unique join code for a vault."""
        query = "SELECT unique_code FROM vaults WHERE name = %s"
        result = self.execute_query(query, (vault_name,), fetch=True)
        return result[0][0] if result else None

    def update_submission_status(self, file_id, new_status):
        """Updates the submission status in the database."""
        query = "UPDATE files SET status = %s WHERE id = %s"
        self.execute_query(query, (new_status, file_id))

    def delete_submission(self, file_id):
        """Deletes the submission file from the database."""
        query = "DELETE FROM files WHERE id = %s"
        self.execute_query(query, (file_id,))

    def get_audit_log(self, vault_id, category_ids, student_id):

        query = """
            SELECT c.name AS category_name, f.filename, f.upload_date, f.status, f.id AS file_id
            FROM categories c
            LEFT JOIN files f ON f.category_id = c.id AND f.uploader_id = %s
            WHERE c.vault_id = %s
        """
        params = [student_id, vault_id]

        if category_ids:
            query += " AND c.id = ANY(%s)"
            params.append(category_ids)

        query += " ORDER BY c.name"

        results = self.execute_query(query, params, fetch=True)

        student_records = []
        for row in results:
            category_name, filename, upload_date, status, file_id = row
            student_records.append({
                "category": category_name,
                "file_name": filename if filename else "No Submission",
                "date": upload_date.strftime('%Y-%m-%d') if upload_date else "--",
                "status": status if status else "Pending",
                "file_id": file_id if file_id else None
            })

        return student_records

    def check_password(self, vault_id, entered_password):
        """Check if the entered password matches the stored password hash for the given vault."""
        query = "SELECT vault_password FROM vaults WHERE id = %s"
        result = self.execute_query(query, (vault_id,), fetch=True)

        if result:
            stored_hash = result[0][0]
            if bcrypt.checkpw(entered_password.encode(), stored_hash.encode()):
                return True
        return False

    def get_vault_password(self, vault_id):
        """Retrieve the hashed password for a specific vault."""
        query = "SELECT password FROM vaults WHERE id = %s"
        result = self.execute_query(query, (vault_id,), fetch=True)
        return result[0][0] if result else None  # Return password if found

    def get_vault_id(self, vault_name, user_id, vault_type):
        """Retrieve the vault ID based on the vault name, user ID, and vault type."""
        query = """
        SELECT id FROM vaults
        WHERE name = %s AND type = %s AND (owner_id = %s OR id IN (SELECT vault_id FROM vault_members WHERE user_id = %s))
        """
        result = self.execute_query(query, (vault_name, vault_type, user_id, user_id), fetch=True)
        return result[0][0] if result else None  # Return vault ID if found

    def add_form_to_db(self, title, url, category_id, created_by):
        query = """
               INSERT INTO forms (title, category_id, form_url, created_by)
               VALUES (%s, %s, %s, %s)
           """
        self.execute_query(query, (title, category_id, url, created_by))

    def form_in_category(self, category_id):
        query = "SELECT title, form_url FROM forms WHERE category_id = %s"
        return self.execute_query(query, (category_id,), fetch=True)

    def delete_vault(self, vault_id):
        """Deletes a vault and its associated data (categories, files, vault_members)"""

        self.cursor.execute("DELETE FROM vault_members WHERE vault_id = %s", (vault_id,))
        self.cursor.execute("DELETE FROM files WHERE category_id IN (SELECT id FROM categories WHERE vault_id = %s)",(vault_id,))
        self.cursor.execute("DELETE FROM categories WHERE vault_id = %s", (vault_id,))
        self.cursor.execute("DELETE FROM vaults WHERE id = %s", (vault_id,))
        self.conn.commit()

    def delete_category(self, category_id):
        """Deletes a category and associated files"""
        self.cursor.execute("DELETE FROM files WHERE category_id = %s", (category_id,))
        self.cursor.execute("DELETE FROM categories WHERE id = %s", (category_id,))
        self.conn.commit()

    def remove_student_from_vault(self, student_id, vault_id):
        """Removes a student from a shared vault"""
        self.cursor.execute("DELETE FROM vault_members WHERE user_id = %s AND vault_id = %s", (student_id, vault_id))
        self.conn.commit()

    def register_user(self, name, password, role):
        """Registers a new user."""
        query = """
           INSERT INTO users (name, password, role, signed_up)
           VALUES (%s, %s, %s, TRUE) ON CONFLICT (name) DO NOTHING;
           """
        self.execute_query(query, (name, password, role))

    def check_user_exists(self, name):
        """Checks if a user exists and returns their role."""
        query = "SELECT role FROM users WHERE name = %s AND signed_up = TRUE"
        result = self.execute_query(query, (name,), fetch=True)
        return result[0][0] if result else None

    def verify_login(self, name, password):
        """Verifies login credentials."""
        query = "SELECT role FROM users WHERE name = %s AND password = %s"
        result = self.execute_query(query, (name, password), fetch=True)
        return result[0][0] if result else None

    def close(self):
        """Closes the database connection."""
        self.cursor.close()
        self.conn.close()




