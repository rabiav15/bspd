import mysql.connector
from pymongo import MongoClient
import time
import pandas as pd

# --- AYARLAR VE VERİ HAZIRLIĞI ---
airlines_data = [
    ('AA', 'American Airlines'), ('AS', 'Alaska Airlines'), ('B6', 'JetBlue Airways'),
    ('CO', 'Continental Airlines'), ('DL', 'Delta Air Lines'), ('EV', 'Atlantic Southeast Airlines'),
    ('F9', 'Frontier Airlines'), ('FL', 'AirTran Airways'), ('HA', 'Hawaiian Airlines'),
    ('MQ', 'American Eagle Airlines'), ('NW', 'Northwest Airlines'), ('OH', 'Comair'),
    ('OO', 'SkyWest Airlines'), ('UA', 'United Airlines'), ('US', 'US Airways'),
    ('WN', 'Southwest Airlines'), ('XE', 'ExpressJet Airlines'), ('YV', 'Mesa Airlines')
]

def run_complex_benchmark():
    print(f"\n{'='*70}")
    print(" KARMAŞIK SORGU (JOIN vs AGGREGATION) VE THROUGHPUT ANALİZİ")
    print(f"{'='*70}")

    try:
        # --- 1. VERİTABANI BAĞLANTILARI VE TABLO KURULUMU ---
        db_mysql = mysql.connector.connect(host="localhost", user="root", password="rootpasword", database="flight_db")
        cursor = db_mysql.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS airlines (code VARCHAR(10) PRIMARY KEY, name VARCHAR(100))")
        cursor.executemany("INSERT IGNORE INTO airlines (code, name) VALUES (%s, %s)", airlines_data)
        db_mysql.commit()

        client_mongo = MongoClient("mongodb://localhost:27018/")
        db_mongo = client_mongo["flight_db"]
        mongo_airlines = [{"code": a[0], "name": a[1]} for a in airlines_data]
        db_mongo["airlines"].drop()
        db_mongo["airlines"].insert_many(mongo_airlines)
        
        # Toplam kayıt sayısını throughput hesaplamak için alalım
        cursor.execute("SELECT COUNT(*) FROM flights")
        total_records = cursor.fetchone()[0]
        print(f"BİLGİ: Toplam {total_records} uçuş kaydı üzerinden işlem yapılıyor.\n")

        # --- 2. MYSQL JOIN TESTİ ---
        sql_join = """
            SELECT a.name, COUNT(f.id) as total_flights
            FROM flights f
            JOIN airlines a ON f.UniqueCarrier = a.code
            GROUP BY a.name
        """
        start = time.time()
        cursor.execute(sql_join)
        mysql_res = cursor.fetchall()
        mysql_time = time.time() - start
        
        # MySQL Throughput (Saniyede işlenen satır sayısı)
        mysql_tp = total_records / mysql_time if mysql_time > 0 else 0
        
        print(f"--- MYSQL ---")
        print(f"Response Time : {mysql_time:.4f} sn")
        print(f"Throughput    : {mysql_tp:.2f} satır/sn")

        # --- 3. MONGODB AGGREGATION TESTİ ---
        pipeline = [
            {
                "$lookup": {
                    "from": "airlines",
                    "localField": "UniqueCarrier",
                    "foreignField": "code",
                    "as": "airline_info"
                }
            },
            {"$unwind": "$airline_info"},
            {
                "$group": {
                    "_id": "$airline_info.name",
                    "total_flights": {"$sum": 1}
                }
            }
        ]
        start = time.time()
        mongo_res = list(db_mongo["flights_collection"].aggregate(pipeline))
        mongo_time = time.time() - start
        
        # MongoDB Throughput (Saniyede işlenen döküman sayısı)
        mongo_tp = total_records / mongo_time if mongo_time > 0 else 0
        
        print(f"\n--- MONGODB ---")
        print(f"Response Time : {mongo_time:.4f} sn")
        print(f"Throughput    : {mongo_tp:.2f} döküman/sn")

        db_mysql.close()
        client_mongo.close()

    except Exception as e:
        print(f"❌ Hata: {e}")

if __name__ == "__main__":
    run_complex_benchmark()