import mysql.connector
from pymongo import MongoClient
import time

def read_performance_throughput():
    print(f"\n{'='*70}")
    print(" OKUMA (READ) PERFORMANS VE THROUGHPUT ANALİZİ")
    print(f"{'='*70}")
    
    try:
        # --- BAĞLANTILAR ---
        mysql_conn = mysql.connector.connect(host="localhost", user="root", password="rootpasword", database="flight_db")
        mysql_cursor = mysql_conn.cursor()

        mongo_client = MongoClient("mongodb://localhost:27018/")
        mongo_db = mongo_client["flight_db"]
        mongo_col = mongo_db["flights_collection"]

        # --- 1. TEK KAYIT SORGULAMA (POINT QUERY) ---
        target_flight = 197
        print(f"\n>>> [SENARYO 1] Tek Kayıt Erişimi (FlightNum: {target_flight})")

        # MySQL Point Read
        start = time.time()
        mysql_cursor.execute(f"SELECT * FROM flights WHERE FlightNum = {target_flight} LIMIT 1")
        mysql_cursor.fetchone()
        mysql_p_time = time.time() - start
        # Saniyede yapılabilecek tekil sorgu sayısı
        mysql_p_tp = 1 / mysql_p_time if mysql_p_time > 0 else 0

        print(f"--- MYSQL ---")
        print(f"Response Time: {mysql_p_time:.6f} sn")
        print(f"Throughput   : {mysql_p_tp:.2f} sorgu/sn")

        # MongoDB Point Read
        start = time.time()
        mongo_col.find_one({"FlightNum": target_flight})
        mongo_p_time = time.time() - start
        # Saniyede yapılabilecek tekil sorgu sayısı
        mongo_p_tp = 1 / mongo_p_time if mongo_p_time > 0 else 0

        print(f"\n--- MONGODB ---")
        print(f"Response Time: {mongo_p_time:.6f} sn")
        print(f"Throughput   : {mongo_p_tp:.2f} sorgu/sn")


        # --- 2. ARALIK SORGULAMA (RANGE QUERY) ---
        min_dist = 2000
        print(f"\n>>> [SENARYO 2] Aralık Sorgulama (Distance > {min_dist} mil)")

        # MySQL Range Read
        start = time.time()
        mysql_cursor.execute(f"SELECT * FROM flights WHERE Distance > {min_dist}")
        mysql_rows = mysql_cursor.fetchall()
        mysql_r_time = time.time() - start
        mysql_count = len(mysql_rows)
        mysql_r_tp = mysql_count / mysql_r_time if mysql_r_time > 0 else 0
        
        print(f"--- MYSQL ---")
        print(f"Kayıt Sayısı : {mysql_count}")
        print(f"Response   : {mysql_r_time:.2f} sn")
        print(f"Throughput   : {mysql_r_tp:.2f} kayıt/sn")

        # MongoDB Range Read
        start = time.time()
        mongo_rows = list(mongo_col.find({"Distance": {"$gt": min_dist}}))
        mongo_r_time = time.time() - start
        mongo_count = len(mongo_rows)
        mongo_r_tp = mongo_count / mongo_r_time if mongo_r_time > 0 else 0
        
        print(f"\n--- MONGODB ---")
        print(f"Kayıt Sayısı : {mongo_count}")
        print(f"Response   : {mongo_r_time:.2f} sn")
        print(f"Throughput   : {mongo_r_tp:.2f} kayıt/sn")

        mysql_conn.close()
        mongo_client.close()

    except Exception as e:
        print(f"Hata: {e}")

if __name__ == "__main__":
    read_performance_throughput()