import pandas as pd
import mysql.connector
from pymongo import MongoClient
import time
import os

# 1. VERİ SETİNİ YÜKLE
csv_path = "C:/perf/flight_delays.csv" 

if not os.path.exists(csv_path):
    print(f"HATA: {csv_path} bulunamadı. Lütfen klasörü kontrol et!")
    exit()

df = pd.read_csv(csv_path, low_memory=False)
# Sütun isimlerindeki olası boşlukları temizleyelim
df.columns = [c.strip() for c in df.columns]

# MySQL Tablandaki Sütunlar (id hariç, çünkü o auto_increment)
valid_columns = [
    'Year', 'Month', 'DayofMonth', 'DayOfWeek', 'DepTime', 'CRSDepTime', 
    'ArrTime', 'CRSArrTime', 'UniqueCarrier', 'FlightNum', 'TailNum', 
    'ActualElapsedTime', 'CRSElapsedTime', 'AirTime', 'ArrDelay', 
    'DepDelay', 'Origin', 'Dest', 'Distance', 'Cancelled', 'Diverted'
]

def test_performance(limit):
    # Belirlenen limit kadar veriyi al ve sadece tabloda olan sütunları seç
    data = df.head(limit)
    # CSV'de olmayan sütunlar varsa hata almamak için kesişimi alıyoruz
    available_cols = [c for c in valid_columns if c in data.columns]
    data_to_insert = data[available_cols]
    
    print(f"\n--- {limit} Kayıt İçin Test Başlatılıyor ---")

    # --- MYSQL TEST ---
    mysql_time = 0
    try:
        mysql_conn = mysql.connector.connect(
            host="localhost", user="root", password="rootpasword", database="flight_db"
        )
        cursor = mysql_conn.cursor()
        
        # NaN (boş) değerleri MySQL için None (NULL) yap
        clean_data = data_to_insert.where(pd.notnull(data_to_insert), None)
        
        cols_str = ", ".join(available_cols)
        placeholders = ", ".join(["%s"] * len(available_cols))
        sql = f"INSERT INTO flights ({cols_str}) VALUES ({placeholders})"
        
        start = time.time()
        cursor.executemany(sql, clean_data.values.tolist())
        mysql_conn.commit()
        mysql_time = time.time() - start
        
        mysql_throughput = limit / mysql_time if mysql_time > 0 else 0  

        print(f"--- MYSQL ---")
        print(f"Response Time: {mysql_time:.4f} sn")
        print(f"Throughput   : {mysql_throughput:.2f} kayıt/sn")
        mysql_conn.close()
    except Exception as e:
        print(f"MySQL Hatası: {e}")

    # --- MONGODB TEST ---
  
    mongo_time = 0  # Hata olsa bile değişkenin tanımlı kalması için en başa al
    try:
        # Portu 27018 yaptık!
        mongo_client = MongoClient("mongodb://localhost:27018/", serverSelectionTimeoutMS=5000)
        db = mongo_client["flight_db"]
        collection = db["flights_collection"]
        
        mongo_data = data_to_insert.to_dict('records')
        
        start = time.time()
        collection.insert_many(mongo_data)
        mongo_time = time.time() - start
        
        mongo_throughput = limit / mongo_time if mongo_time > 0 else 0

        print(f"\n--- MONGODB ---")
        print(f"Response Time: {mongo_time:.4f} sn")
        print(f"Throughput   : {mongo_throughput:.2f} kayıt/sn")        
        mongo_client.close()
    except Exception as e:
        print(f"MongoDB Bağlantı Hatası: {e}")
        mongo_time = 0

# Deneyleri Çalıştır
results = {}
for size in [10000, 100000, 1000000]:
    results[size] = test_performance(size)