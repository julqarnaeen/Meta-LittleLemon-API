# Meta Little Lemon API

The Meta Little Lemon API is a comprehensive RESTful API backend built using Django and Django REST Framework. It serves as the backbone for the Little Lemon restaurant application, facilitating operations such as browsing menu items, managing user carts, placing and tracking orders, and handling user roles. The system enforces strict role-based access control, ensuring that Admins, Managers, Delivery Crew members, and Customers have the appropriate permissions to view or modify resources. Authentication is securely managed using token-based authentication via Djoser.

## How to run (Using Pipenv)

Make sure you have Pipenv installed in your local machine environment. Then Open any IDE or local machine terminal.

1. Install dependencies and activate shell:

   ```bash
   pipenv install django
   ```

   ```bash
   pipenv shell
   ```

   ```bash
   pipenv install djangorestframework
   ```

   ```bash
   pipenv install djoser
   ```

2. Run migrations:

   ```bash
   python manage.py makemigrations
   ```

   ```bash
   python manage.py migrate
   ```

3. Start the dev server:

   ```bash
   python manage.py runserver
   ```

**Admin:**
- **username:** john
- **password:** john123

> **Note:** All protected endpoints require the `Authorization: Token <token_key>` header.

---

## How to run for Windows PowerShell

Make sure you install python and django webframework in your local machine environment. Then Open any IDE or local machine terminal.

1. Install dependencies:

   ```powershell
   cd .\workplace\littlelemon
   ```

   ```powershell
   python -m venv .venv
   ```

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   ```powershell
   python -m pip install Django==6.0.5
   ```

2. Start the dev server:

   ```powershell
   python manage.py runserver
   ```

3. Open the address in browser

   ```
   http://127.0.0.1:8000/
   ```
