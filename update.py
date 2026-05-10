import mysql.connector
from pymongo import MongoClient
import time

def update_performance():
    print(f"\n{'='*75}")
    print(" UPDATE PERFORMANCE: DISTANCE > 2000 -> SET DISTANCE = 3000")
    print(f"{'='*75}")
    
    try:
        # --- BAĞLANTILAR ---
        mysql_conn = mysql.connector.connect(host="localhost", user="root", password="rootpasword", database="flight_db")
        mysql_cursor = mysql_conn.cursor()

        mongo_client = MongoClient("mongodb://localhost:27018/")
        mongo_db = mongo_client["flight_db"]
        mongo_col = mongo_db["flights_collection"]

        # Senaryo: Mesafesi 2000'den büyük olan uçuşları 3000 mil yap.
        old_dist_limit = 2000
        new_dist_value = 3000
        print(f">>> Hedef: Distance > {old_dist_limit} olan kayıtlar aranıyor.")
        print(f">>> İşlem: Distance = {new_dist_value} olarak güncelleniyor.")

        # 1. MYSQL UPDATE & THROUGHPUT
        # CAST kullanarak tip uyuşmazlığını önlüyoruz.
        mysql_update_query = f"""
            UPDATE flights 
            SET Distance = {new_dist_value} 
            WHERE CAST(Distance AS SIGNED) > {old_dist_limit}
        """
        
        start = time.time()
        mysql_cursor.execute(mysql_update_query)
        mysql_conn.commit()
        mysql_time = time.time() - start
        
        mysql_count = mysql_cursor.rowcount
        mysql_tp = mysql_count / mysql_time if mysql_time > 0 else 0
        
        print(f"\n--- MYSQL ---")
        print(f"Güncellenen Kayıt : {mysql_count}")
        print(f"Response Time     : {mysql_time:.4f} sn")
        print(f"Throughput        : {mysql_tp:.2f} update/sn")

        # 2. MONGODB UPDATE & THROUGHPUT
        # $gt = greater than (büyüktür), $set = değeri doğrudan ayarla
        start = time.time()
        res = mongo_col.update_many(
            {"Distance": {"$gt": old_dist_limit}},
            {"$set": {"Distance": new_dist_value}}
        )
        mongo_time = time.time() - start
        
        mongo_count = res.modified_count
        mongo_tp = mongo_count / mongo_time if mongo_time > 0 else 0
        
        print(f"\n--- MONGODB ---")
        print(f"Güncellenen Kayıt : {mongo_count}")
        print(f"Response Time     : {mongo_time:.4f} sn")
        print(f"Throughput        : {mongo_tp:.2f} update/sn")

        if mysql_count == 0 and mongo_count == 0:
            print(f"\n⚠️ UYARI: Belirtilen kriterde (> {old_dist_limit}) kayıt bulunamadı.")

        mysql_conn.close()
        mongo_client.close()

    except Exception as e:
        print(f"❌ Hata: {e}")

if __name__ == "__main__":
    update_performance()