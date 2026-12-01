
from database import get_connection


connection = get_connection()

if connection:
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM products")

    records = cursor.fetchall()

    print("\nProducts stored in MySQL:\n")

    for product in records:
        print(product)

    cursor.close()
    connection.close()
