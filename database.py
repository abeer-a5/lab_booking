import pymysql
import os
from dotenv import load_dotenv

# .env dosyasındaki bilgileri okuma
load_dotenv()

# MySQL veritabanı ile bağlantı kurma
def get_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        cursorclass=pymysql.cursors.DictCursor
    )


# Veritabanı bağlantısını test etme
if __name__ == "__main__":
    connection = get_connection()

    cursor = connection.cursor()

    # Cihazları listeleme
    cursor.execute("SELECT * FROM equipment")
    print(cursor.fetchall())

    # Bağlantıyı kapatma
    cursor.close()
    connection.close()