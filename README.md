# PothosPCs

A Flask + MySQL storefront for custom-built PCs. Customers can browse and view PCs, register and log in, manage a shopping cart, check out, and view their account and order history. Employees with authorized roles can access the employee dashboard and administrative features to manage PC inventory.

## Requirements

- Python 3
- MySQL or MariaDB
- MySQL running locally on port `3306`
- pip (Python package installer)
- A web browser
- VS Code or another code editor (recommended)

## Setup

### 1. Download the Project

Clone the project repository from GitHub or download the project files.

Open the project folder in VS Code or a terminal.

### 2. Create the Database and Database User

Make sure MySQL or MariaDB is running.

Create the database and database user by executing `perms.txt` as a MySQL administrator:

```bash
mysql -u root -p < perms.txt
```

This creates the `pothos_pcs` database and the database user required by the application.

### 3. Create the Tables and Populate the Database

Execute `statements.txt` to create the database tables and insert the sample data:

```bash
mysql -u testuser -p pothos_pcs < statements.txt
```

Enter the database user's password when prompted.

**Important:** The SQL file contains table creation and sample data statements. Review the script before executing it on a database containing data you want to keep.

### 4. Configure the Database Connection

Open `db.py` and verify that the connection settings match your local MySQL configuration.

The connection settings include:

- Host: `localhost`
- Port: `3306`
- Database: `pothos_pcs`
- Username: The database user created in `perms.txt`
- Password: The password configured for that database user

Each developer may need to adjust these settings depending on their local database configuration.

### 5. Set Up Python and Install Dependencies

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows:**

```bash
.venv\Scripts\activate
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

Install the required dependencies:

```bash
pip install flask mysql-connector-python
```

### 6. Create an Administrator Account

Each developer using a separate local database must create an Administrator employee account to access the administrative dashboard.

Run the administrator setup script:

```bash
python create_admin.py
```

Follow the prompts to enter the employee's first name, last name, email, and password.

The script creates an employee with the `Administrator` role. Passwords are hashed before being stored in the database.

After creating the account, use the Employee Login page to access the administrative features.

### 7. Run the Application

Make sure MySQL is running and the Python virtual environment is activated.

Start the Flask application:

```bash
python app.py
```

Open a web browser and navigate to:

http://127.0.0.1:5000

The application should now be running locally.

## Running the Application

To start the application again after the initial setup:

1. Start MySQL or MariaDB.
2. Open a terminal in the project folder.
3. Activate the Python virtual environment.
4. Run:

```bash
python app.py
```

5. Open http://127.0.0.1:5000 in your browser.

## Software Versions

Record the versions used during development and testing:

- Python: 3.14.2
- MySQL or MariaDB: 9.6.0
- Flask: 3.1.3
- mysql-connector-python: 26.10.0
- Bootstrap: 5.3.3

To check your Python version:

```bash
python --version
```

To check your MySQL or MariaDB version, execute this query in MySQL:

```sql
SELECT VERSION();
```

To check the installed Flask and MySQL connector versions:

```bash
pip show flask
pip show mysql-connector-python
```

## Project Layout

```text
pothosPCs/
│
├── app.py                  # Flask application entry point
├── db.py                   # MySQL database connection
├── create_admin.py         # Local Administrator account setup
├── statements.txt          # Database schema and sample data
├── perms.txt               # Database and user setup
├── README.md               # Project documentation
│
├── routes/                 # Flask application routes and blueprints
│
├── templates/              # Jinja HTML templates
│   └── admin/              # Administrative dashboard templates
│
├── static/                 # CSS, images, and other static files
│
└── .venv/                  # Python virtual environment (local)
```

## Additional Notes

- Each developer using a separate local database must configure their own database connection and create their own Administrator account.
- Customer accounts and employee accounts are separate.
- Administrative access is restricted to employees with the `Manager` or `Administrator` role.
- The application uses Flask, Jinja templates, Bootstrap, and MySQL.
- Do not commit real passwords or sensitive database credentials to the repository.