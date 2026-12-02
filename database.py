
import os
import mysql.connector
from dotenv import load_dotenv
from mysql.connector import Error

load_dotenv()


def get_connection():
    """Create and return a MySQL database connection."""

    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME", "ethnicwear_db"),
        )

        if connection.is_connected():
            return connection

        return None

    except Error as error:
        print(f"Database connection failed: {error}")
        return None


if __name__ == "__main__":
    connection = get_connection()

    if connection:
        print("MySQL connected successfully!")
        connection.close()
