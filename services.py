from db_config import get_connection
import mysql.connector


class OrderService:

    def place_order(self, customer_id, cylinder_id, quantity, payment_mode):
        connection = get_connection()

        if not connection:
            print("Database connection failed.")
            return

        cursor = connection.cursor()

        try:
            connection.start_transaction()

            # 1️⃣ Check stock
            cursor.execute(
                "SELECT stock_quantity, price FROM cylinders WHERE cylinder_id = %s",
                (cylinder_id,)
            )
            result = cursor.fetchone()

            if not result:
                print("Invalid cylinder ID")
                connection.rollback()
                return

            stock, price = result

            if stock < quantity:
                print("Insufficient stock")
                connection.rollback()
                return

            total_amount = price * quantity

            # 2️⃣ Create order
            cursor.execute(
                "INSERT INTO orders (customer_id, order_date, total_amount) VALUES (%s, CURDATE(), %s)",
                (customer_id, total_amount)
            )

            order_id = cursor.lastrowid

            # 3️⃣ Insert order item
            cursor.execute(
                "INSERT INTO order_items (order_id, cylinder_id, quantity) VALUES (%s, %s, %s)",
                (order_id, cylinder_id, quantity)
            )

            # 4️⃣ Deduct stock
            cursor.execute(
                "UPDATE cylinders SET stock_quantity = stock_quantity - %s WHERE cylinder_id = %s",
                (quantity, cylinder_id)
            )

            # 5️⃣ Insert payment
            cursor.execute(
                """INSERT INTO payments 
                   (order_id, payment_date, amount, payment_mode, payment_status) 
                   VALUES (%s, CURDATE(), %s, %s, 'Success')""",
                (order_id, total_amount, payment_mode)
            )

            connection.commit()
            print("Order placed successfully!")

        except mysql.connector.Error as e:
            print("Error occurred:", e)
            connection.rollback()

        finally:
            cursor.close()
            connection.close()

    # 🔥 View Orders (JOIN)
    def view_orders(self):
        connection = get_connection()

        if not connection:
            print("Database connection failed.")
            return

        cursor = connection.cursor()

        try:
            query = """
                SELECT 
                    o.order_id,
                    c.name,
                    cy.type,
                    oi.quantity,
                    o.total_amount,
                    o.status,
                    o.order_date
                FROM orders o
                JOIN customers c ON o.customer_id = c.customer_id
                JOIN order_items oi ON o.order_id = oi.order_id
                JOIN cylinders cy ON oi.cylinder_id = cy.cylinder_id
                ORDER BY o.order_id DESC;
            """

            cursor.execute(query)
            results = cursor.fetchall()

            if not results:
                print("No orders found.")
                return

            print("\n===== ORDER DETAILS =====")
            for row in results:
                print(f"""
Order ID      : {row[0]}
Customer Name : {row[1]}
Cylinder Type : {row[2]}
Quantity      : {row[3]}
Total Amount  : ₹{row[4]}
Status        : {row[5]}
Order Date    : {row[6]}
-------------------------------
""")

        except mysql.connector.Error as e:
            print("Error occurred:", e)

        finally:
            cursor.close()
            connection.close()

    # 🔥 Update Order Status
    def update_order_status(self, order_id, new_status):
        connection = get_connection()

        if not connection:
            print("Database connection failed.")
            return

        cursor = connection.cursor()

        try:
            cursor.execute(
                "UPDATE orders SET status = %s WHERE order_id = %s",
                (new_status, order_id)
            )

            if cursor.rowcount == 0:
                print("Order not found.")
            else:
                connection.commit()
                print("Order status updated successfully!")

        except mysql.connector.Error as e:
            print("Error occurred:", e)
            connection.rollback()

        finally:
            cursor.close()
            connection.close()
