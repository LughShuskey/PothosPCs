
from getpass import getpass
from werkzeug.security import generate_password_hash
from db import get_db_connection


def create_admin():
    connection = get_db_connection()

    if connection is None:
        print("Could not connect to the database.")
        return

    cursor = connection.cursor()

    try:
        print("\nCreate Administrator Account")
        print("----------------------------")

        first_name = input("First name: ").strip()
        last_name = input("Last name: ").strip()
        email = input("Email: ").strip().lower()

        # Check whether the email already exists
        cursor.execute(
            "SELECT emp_ID FROM Employee WHERE email = %s",
            (email,)
        )

        if cursor.fetchone():
            print("An employee with this email already exists.")
            return

        password = getpass("Password: ")
        confirm_password = getpass("Confirm password: ")

        if not first_name or not last_name or not email:
            print("Please fill in all required fields.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        if len(password) < 8:
            print("Password must be at least 8 characters.")
            return

        # Hash the password before storing it
        hashed_password = generate_password_hash(password)

        cursor.execute("""
            INSERT INTO Employee
                (first_name, last_name, role, email, password)
            VALUES
                (%s, %s, %s, %s, %s)
        """, (
            first_name,
            last_name,
            "Administrator",
            email,
            hashed_password
        ))

        connection.commit()

        print("\nAdministrator account created successfully!")
        print("You can now log in through the Employee Login page.")

    except Exception as error:
        connection.rollback()
        print(f"Error creating administrator: {error}")

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    create_admin()
