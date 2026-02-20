import mysql.connector

def get_connection():
    try:
        connection = mysql.connector.connect(
            host="127.0.0.1",
            port=3307,
            user="root",
            password="Vinay@15",  # put your real password
            database="gas_agency_db"
        )
        return connection
    except mysql.connector.Error as e:
        print("Database connection failed:", e)
        return None
