import mysql.connector
from pymongo import MongoClient

def veritabanini_sifirla():
    print("--- Veritabanları Temizleniyor ---")

    # 1. MYSQL TEMİZLEME
    try:
        mysql_conn = mysql.connector.connect(
            host="localhost", 
            user="root", 
            password="rootpasword", 
            database="flight_db"
        )
        cursor = mysql_conn.cursor()
        
        # TRUNCATE, DELETE'den daha hızlıdır ve ID sayacını da sıfırlar
        cursor.execute("TRUNCATE TABLE flights;")
        mysql_conn.commit()
        
        print("✔ MySQL 'flights' tablosu sıfırlandı.")
        mysql_conn.close()
    except Exception as e:
        print(f"❌ MySQL Temizleme Hatası: {e}")

    # 2. MONGODB TEMİZLEME
    try:
        # Senin yeni portun olan 27018'i kullanıyoruz
        mongo_client = MongoClient("mongodb://localhost:27018/")
        db = mongo_client["flight_db"]
        
        # Koleksiyonu tamamen silmek (drop) en hızlı yöntemdir
        db["flights_collection"].drop()
        
        print("✔ MongoDB 'flights_collection' koleksiyonu silindi (Sıfırlandı).")
        mongo_client.close()
    except Exception as e:
        print(f"❌ MongoDB Temizleme Hatası: {e}")

if __name__ == "__main__":
    veritabanini_sifirla()