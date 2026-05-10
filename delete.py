import mysql.connector
from pymongo import MongoClient
import time

def delete():
    print(f"\n{'='*70}")
    print(" SİLME (DELETE) PERFORMANS VE THROUGHPUT ANALİZİ")
    print(f"{'='*70}")
    
    try:
        # MySQL Bağlantısı
        mysql_conn = mysql.connector.connect(host="localhost", user="root", password="rootpasword", database="flight_db")
        mysql_cursor = mysql_conn.cursor()

        # MongoDB Bağlantısı (Port: 27018)
        mongo_client = MongoClient("mongodb://localhost:27018/")
        mongo_db = mongo_client["flight_db"]
        mongo_col = mongo_db["flights_collection"]

        # 1. VERİ KONTROLÜ (Adil test için)
        sample = mongo_col.find_one({"Cancelled": {"$exists": True}})
        if not sample:
            print("❌ HATA: MongoDB'de veri bulunamadı! Lütfen önce insert yapın.")
            return

        # --- 2. MYSQL SİLME TESTİ ---
        print("\n>>> [MYSQL] Cancelled = 1 olan kayıtlar siliniyor...")
        start = time.time()
        # MySQL'de boolean/tinyint 1 olarak sorgulanır
        mysql_cursor.execute("DELETE FROM flights WHERE Cancelled = 1")
        mysql_conn.commit()
        mysql_time = time.time() - start
        
        mysql_count = mysql_cursor.rowcount
        # Throughput: Saniyede silinen kayıt sayısı
        mysql_tp = mysql_count / mysql_time if mysql_time > 0 else 0
        
        print(f"MySQL Sonuç:")
        print(f"Silinen Kayıt  : {mysql_count}")
        print(f"Response Time  : {mysql_time:.4f} sn")
        print(f"Throughput     : {mysql_tp:.2f} silme/sn")

        # --- 3. MONGODB SİLME TESTİ ---
        print("\n>>> [MONGODB] Cancelled = True olan kayıtlar siliniyor...")
        start = time.time()
        # MongoDB'de verilerin bool (True) olduğunu saptamıştık
        res = mongo_col.delete_many({"Cancelled": True})
        mongo_time = time.time() - start
        
        mongo_count = res.deleted_count
        # Throughput: Saniyede silinen kayıt sayısı
        mongo_tp = mongo_count / mongo_time if mongo_time > 0 else 0
        
        print(f"MongoDB Sonuç:")
        print(f"Silinen Kayıt  : {mongo_count}")
        print(f"Response Time  : {mongo_time:.4f} sn")
        print(f"Throughput     : {mongo_tp:.2f} silme/sn")

        mysql_conn.close()
        mongo_client.close()

    except Exception as e:
        print(f"❌ HATA: {e}")

if __name__ == "__main__":
    delete()