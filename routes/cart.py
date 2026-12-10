
from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, session, abort
from db import get_db_connection

cart = Blueprint("cart", __name__)

PAYMENT_METHODS = ["Credit Card", "Debit Card", "PayPal"]


def get_cart_quantities():
    """Return the cart as a dictionary of PC IDs and quantities."""

    saved_cart = session.get("cart", {})

    # Convert an older cart list into the new dictionary format.
    # This prevents problems if a customer already has an old cart session.
    if isinstance(saved_cart, list):
        quantities = {str(pc_id): 1 for pc_id in saved_cart}

    elif isinstance(saved_cart, dict):
        quantities = {}

        for pc_id, quantity in saved_cart.items():
            try:
                pc_id = str(int(pc_id))
                quantity = int(quantity)

                if quantity > 0:
                    quantities[pc_id] = quantity

            except (ValueError, TypeError):
                continue

    else:
        quantities = {}

    session["cart"] = quantities
    return quantities


def get_cart_pcs(cursor):
    """Return the PCs in the session cart, in the order they were added."""

    quantities = get_cart_quantities()

    if not quantities:
        return []

    cart_ids = [int(pc_id) for pc_id in quantities]
    placeholders = ", ".join(["%s"] * len(cart_ids))

    cursor.execute(f"""
        SELECT pc_ID, model_name, price, specs, image
        FROM PC
        WHERE pc_ID IN ({placeholders})
    """, tuple(cart_ids))

    pcs = cursor.fetchall()

    # Keep the original cart order and attach each PC's quantity.
    pcs.sort(key=lambda pc: cart_ids.index(pc["pc_ID"]))

    for pc in pcs:
        pc["quantity"] = quantities[str(pc["pc_ID"])]

    # Remove any PCs that no longer exist in the database.
    existing_ids = {str(pc["pc_ID"]) for pc in pcs}
    session["cart"] = {
        pc_id: quantity
        for pc_id, quantity in quantities.items()
        if pc_id in existing_ids
    }

    return pcs


@cart.route("/cart")
def view_cart():
    pcs = []

    if session.get("cart"):
        connection = get_db_connection()

        if connection is None:
            return "<h1>Database connection failed!</h1>"

        cursor = connection.cursor(dictionary=True)
        pcs = get_cart_pcs(cursor)

        cursor.close()
        connection.close()

    subtotal = sum(pc["price"] * pc["quantity"] for pc in pcs)

    return render_template("cart.html", pcs=pcs, subtotal=subtotal)



@cart.route("/cart/add/<int:pc_id>", methods=["POST"])
def add_to_cart(pc_id):
    quantities = get_cart_quantities()
    pc_id = str(pc_id)

    try:
        quantity = int(request.form.get("quantity", 1))
    except (ValueError, TypeError):
        quantity = 1

    quantity = max(1, quantity)

    # Add the selected quantity to the existing cart quantity.
    quantities[pc_id] = quantities.get(pc_id, 0) + quantity

    session["cart"] = quantities

    return redirect(url_for("cart.view_cart"))


@cart.route("/cart/increase/<int:pc_id>", methods=["POST"])
def increase_quantity(pc_id):
    quantities = get_cart_quantities()
    pc_id = str(pc_id)

    if pc_id in quantities:
        quantities[pc_id] += 1

    session["cart"] = quantities

    return redirect(url_for("cart.view_cart"))


@cart.route("/cart/decrease/<int:pc_id>", methods=["POST"])
def decrease_quantity(pc_id):
    quantities = get_cart_quantities()
    pc_id = str(pc_id)

    if pc_id in quantities and quantities[pc_id] > 1:
        quantities[pc_id] -= 1

    session["cart"] = quantities

    return redirect(url_for("cart.view_cart"))


@cart.route("/cart/remove/<int:pc_id>", methods=["POST"])
def remove_from_cart(pc_id):
    quantities = get_cart_quantities()
    quantities.pop(str(pc_id), None)

    session["cart"] = quantities

    return redirect(url_for("cart.view_cart"))


@cart.route("/checkout", methods=["GET", "POST"])
def checkout():

    if "customer_id" not in session:
        return redirect(url_for("customers.login", next=url_for("cart.checkout")))

    connection = get_db_connection()

    if connection is None:
        return "<h1>Database connection failed!</h1>"

    cursor = connection.cursor(dictionary=True)
    pcs = get_cart_pcs(cursor)

    if not pcs:
        cursor.close()
        connection.close()
        return redirect(url_for("cart.view_cart"))

    total = sum(pc["price"] * pc["quantity"] for pc in pcs)
    error = None

    if request.method == "POST":

        payment_method = request.form.get("payment_method", "")

        if payment_method not in PAYMENT_METHODS:
            error = "Please choose a payment method."

        else:
            try:
                # Create the order.
                cursor.execute("""
                    INSERT INTO Orders
                    (order_date, total_price, payment_method, customer_ID)
                    VALUES (%s, %s, %s, %s)
                """, (
                    date.today(),
                    total,
                    payment_method,
                    session["customer_id"]
                ))

                order_id = cursor.lastrowid

                # Record each PC and its selected quantity.
                for pc in pcs:
                    cursor.execute("""
                        INSERT INTO OrderItem
                        (order_ID, pc_ID, quantity, unit_price)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        order_id,
                        pc["pc_ID"],
                        pc["quantity"],
                        pc["price"]
                    ))

                connection.commit()
                session["cart"] = {}

                cursor.close()
                connection.close()

                return redirect(url_for("cart.order_confirmation", order_id=order_id))

            except Exception:
                connection.rollback()
                error = "There was a problem placing your order. Please try again."

    cursor.close()
    connection.close()

    return render_template(
        "checkout.html",
        pcs=pcs,
        total=total,
        payment_methods=PAYMENT_METHODS,
        error=error
    )


@cart.route("/orders/<int:order_id>")
def order_confirmation(order_id):

    if "customer_id" not in session:
        return redirect(url_for("customers.login"))

    connection = get_db_connection()

    if connection is None:
        return "<h1>Database connection failed!</h1>"

    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT order_ID, order_date, total_price, payment_method
        FROM Orders
        WHERE order_ID = %s AND customer_ID = %s
    """, (order_id, session["customer_id"]))

    order = cursor.fetchone()

    if order is None:
        cursor.close()
        connection.close()
        abort(404)

    # Retrieve the PCs and quantities through OrderItem.
    cursor.execute("""
        SELECT PC.pc_ID, PC.model_name, PC.specs, PC.image,
               OrderItem.quantity, OrderItem.unit_price
        FROM PC, OrderItem
        WHERE PC.pc_ID = OrderItem.pc_ID
        AND OrderItem.order_ID = %s
    """, (order_id,))

    pcs = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("order_confirmation.html", order=order, pcs=pcs)
