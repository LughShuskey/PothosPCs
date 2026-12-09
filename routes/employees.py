
from flask import Blueprint, render_template, request, redirect, url_for, session, abort
from werkzeug.security import check_password_hash
from db import get_db_connection

employees = Blueprint("employees", __name__)


ALLOWED_ADMIN_ROLES = ["Manager", "Administrator"]


@employees.route("/employee/login", methods=["GET", "POST"])
def login():

    error = None

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        if connection is None:
            error = "Could not connect to the database."

        else:
            cursor = connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT emp_ID, first_name, last_name, email, password, role
                FROM Employee
                WHERE email = %s
            """, (email,))

            employee = cursor.fetchone()

            cursor.close()
            connection.close()

            if employee and check_password_hash(employee["password"], password):

                if employee["role"] not in ALLOWED_ADMIN_ROLES:
                    error = "You do not have permission to access the admin area."

                else:
                    session.clear()

                    session["employee_id"] = employee["emp_ID"]
                    session["employee_name"] = employee["first_name"]
                    session["employee_role"] = employee["role"]

                    return redirect(url_for("admin.dashboard"))

            else:
                error = "Invalid email or password."

    return render_template("employee_login.html", error=error)

@employees.route("/employee/account")
def account():

    # Make sure an employee is logged in
    if "employee_id" not in session:
        return redirect(url_for("employees.login"))

    connection = get_db_connection()

    if connection is None:
        abort(503)

    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT first_name, last_name, email, role
        FROM Employee
        WHERE emp_ID = %s
    """, (session["employee_id"],))

    employee = cursor.fetchone()

    cursor.close()
    connection.close()

    if employee is None:
        session.clear()
        return redirect(url_for("employees.login"))

    return render_template("employee_account.html", employee=employee)

@employees.route("/employee/logout")
def logout():

    session.clear()

    return redirect(url_for("main.home"))
