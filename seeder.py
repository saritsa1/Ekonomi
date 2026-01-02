import sqlite3
import random
import os
from datetime import datetime, timedelta

# --- KONFIGURASI ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "database_keuangan.db")

# Data Random biar terlihat nyata
MAKANAN = ["Nasi Goreng", "Ayam Geprek", "Mie Ayam", "Soto Ayam", "Warung Tegal", "Kopi Kenangan", "Mixue", "Seblak"]
TRANSPORT = ["Isi Bensin", "Gojek Kampus", "Grab ke Mall", "Parkir", "Service Motor"]
HIBURAN = ["Nonton Bioskop", "Netflix Premium", "Spotify", "Beli Game Steam", "Topup Mobile Legends"]
BELANJA = ["Baju Uniqlo", "Skincare", "Sabun & Sampo", "Pulsa & Kuota", "Buku Tulis"]
TAGIHAN = ["Bayar Kos", "Listrik", "Iuran Warga"]

def generate_data():
    print(f"Target Database: {DB_NAME}")
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. Bersihkan Data Lama
    print(">> Menghapus data lama...")
    cursor.execute("DELETE FROM transaksi")
    cursor.execute("DELETE FROM sqlite_sequence WHERE name='transaksi'") # Reset ID jadi 1 lagi
    conn.commit()

    # 2. Setup Tanggal
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 12, 31)
    current_date = start_date
    
    total_data = 0
    batch_data = []

    print(">> Sedang meracik data keuangan (2024-2025)...")

    while current_date <= end_date:
        tgl_str = current_date.strftime("%Y-%m-%d")
        day_num = current_date.day
        is_weekend = current_date.weekday() >= 5 # 5=Sabtu, 6=Minggu

        # --- A. PEMASUKAN BULANAN (Setiap tanggal 25) ---
        if day_num == 25:
            # Gaji Utama
            gaji = random.randint(4500000, 6000000)
            batch_data.append((tgl_str, "Gaji Bulanan", gaji, "PEMASUKAN", "Gaji", "08:00"))
            
            # Bonus Kadang-kadang
            if random.random() > 0.7:
                bonus = random.choice([500000, 1000000])
                batch_data.append((tgl_str, "Bonus Project", bonus, "PEMASUKAN", "Bonus", "09:00"))

        # --- B. PENGELUARAN RUTIN (Tagihan tgl 1-5) ---
        if day_num == 2:
            batch_data.append((tgl_str, "Bayar Uang Kos", 800000, "PENGELUARAN", "Tagihan", "10:00"))
            batch_data.append((tgl_str, "Token Listrik", 100000, "PENGELUARAN", "Tagihan", "10:05"))

        # --- C. PENGELUARAN HARIAN (Makan & Transport) ---
        # Makan Siang
        makan1 = random.choice(MAKANAN)
        harga1 = random.randint(15000, 35000)
        batch_data.append((tgl_str, makan1, harga1, "PENGELUARAN", "Makanan", "12:30"))

        # Makan Malam (70% kemungkinan makan malam beli)
        if random.random() > 0.3:
            makan2 = random.choice(MAKANAN)
            harga2 = random.randint(12000, 25000)
            batch_data.append((tgl_str, makan2, harga2, "PENGELUARAN", "Makanan", "19:00"))

        # Transport (50% kemungkinan keluar rumah)
        if random.random() > 0.5:
            trans = random.choice(TRANSPORT)
            biaya = random.randint(10000, 50000)
            batch_data.append((tgl_str, trans, biaya, "PENGELUARAN", "Transport", "07:30"))

        # --- D. PENGELUARAN WEEKEND (Hiburan & Belanja) ---
        if is_weekend:
            if random.random() > 0.4: # Sering jajan pas weekend
                hiburan = random.choice(HIBURAN)
                biaya_h = random.randint(50000, 200000)
                batch_data.append((tgl_str, hiburan, biaya_h, "PENGELUARAN", "Hiburan", "20:00"))
            
            if random.random() > 0.7:
                belanja = random.choice(BELANJA)
                biaya_b = random.randint(30000, 300000)
                batch_data.append((tgl_str, belanja, biaya_b, "PENGELUARAN", "Belanja", "16:00"))

        # Lanjut ke hari besok
        current_date += timedelta(days=1)

    # 3. Eksekusi Insert Sekaligus (Biar Cepat)
    print(f">> Menyimpan {len(batch_data)} transaksi ke database...")
    cursor.executemany("""
        INSERT INTO transaksi (tanggal, deskripsi, nominal, tipe, kategori, waktu)
        VALUES (?, ?, ?, ?, ?, ?)
    """, batch_data)

    conn.commit()
    conn.close()
    print(">> SELESAI! Database sudah terisi data 2 Tahun.")
    print(">> Silakan jalankan 'python main.py' sekarang.")

if __name__ == "__main__":
    # Cek dulu database ada atau nggak
    if not os.path.exists(DB_NAME):
        print("Database belum ada. Jalankan main.py dulu sekali untuk membuat file .db!")
    else:
        generate_data()