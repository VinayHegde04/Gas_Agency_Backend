from services import OrderService

if __name__ == "__main__":
    service = OrderService()

    print("\n1. Place Order")
    print("2. View Orders")
    print("3. Update Order Status")

    choice = input("Enter your choice: ")

    if choice == "1":
        service.place_order(
            customer_id=1,
            cylinder_id=1,
            quantity=1,
            payment_mode="UPI"
        )

    elif choice == "2":
        service.view_orders()

    elif choice == "3":
        order_id = int(input("Enter Order ID: "))
        new_status = input("Enter new status (Booked/Delivered/Cancelled): ")
        service.update_order_status(order_id, new_status)

    else:
        print("Invalid choice")
