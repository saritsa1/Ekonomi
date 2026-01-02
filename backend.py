import sqlite3, os
from collections import deque
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def get_db_name():
    active = os.environ.get("ACTIVE_DB", "database_keuangan_wira.db")
    return os.path.join(BASE_DIR, active)


KAT_PENGELUARAN = [
    "Makanan", "Minuman", "Transport", "Belanja",
    "Tagihan", "Hiburan", "Kesehatan", "Pendidikan", "Lainnya"
]

KAT_PEMASUKAN = [
    "Gaji", "Bonus", "Tunjangan", "Penjualan",
    "Investasi", "Hadiah", "Lainnya"
]

class Node:
    def __init__(self, data): self.data, self.next, self.prev = data, None, None

class DoublyLinkedList:
    def __init__(self): self.head = self.tail = None; self.size = 0
    def clear(self): self.__init__()
    
    def append(self, data):
        n = Node(data)
        if not self.head: self.head = self.tail = n
        else: self.tail.next, n.prev, self.tail = n, self.tail, n
        self.size += 1

    def remove_by_id(self, tid):
        curr = self.head
        while curr:
            if curr.data.id == tid:
                if curr.prev: curr.prev.next = curr.next
                else: self.head = curr.next
                if curr.next: curr.next.prev = curr.prev
                else: self.tail = curr.prev
                self.size -= 1; return True
            curr = curr.next
        return False

    def to_list(self):
        res, curr = [], self.head
        while curr: res.append(curr.data); curr = curr.next
        return res

class Transaksi:
    def __init__(self, tgl, desc, nom, tipe, kat, id=None, wkt=None):
        self.id, self.tanggal, self.deskripsi, self.nominal, self.tipe, self.kategori = id, tgl, desc, nom, tipe, kat
        self.waktu = wkt if wkt else datetime.now().strftime("%H:%M")

class FinanceBackend:
    def __init__(self, username):
        self.username = username
        self.saldo = 0
        self.buku_besar_ll = DoublyLinkedList()
        self.antrean_pending = deque()
        self.riwayat_stack = []

        # path database berdasarkan username
        db_path = os.path.join(BASE_DIR, f"database_keuangan_{username}.db")
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

        # buat tabel jika belum ada
        self._query('''
            CREATE TABLE IF NOT EXISTS transaksi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tanggal TEXT,
                deskripsi TEXT,
                nominal INTEGER,
                tipe TEXT,
                kategori TEXT,
                waktu TEXT
            )
        ''')

        self.load_data()

    def _query(self, sql, params=(), ret_id=False, ret_rows=False):
        try:
            with sqlite3.connect(get_db_name()) as conn:
                cur = conn.execute(sql, params); conn.commit()
                # FIX: Mengembalikan True jika sukses tapi tidak butuh data balik (untuk DELETE/UPDATE)
                return cur.lastrowid if ret_id else (cur.fetchall() if ret_rows else True)
        except Exception as e: print(f"DB Error: {e}"); return None

    def load_data(self):
        self.buku_besar_ll.clear(); self.saldo = 0
        for r in self._query("SELECT * FROM transaksi ORDER BY id ASC", ret_rows=True) or []:
            t = Transaksi(r[1], r[2], r[3], r[4], r[5], id=r[0], wkt=r[6])
            self.buku_besar_ll.append(t); self.calc_saldo(t, 1)

    def get_all_data(self): return self.buku_besar_ll.to_list()
    
    def tambah_queue(self, *args):
        t = Transaksi(*args); self.antrean_pending.append(t); return t

    def proses_queue(self):
        if not self.antrean_pending: return None
        t = self.antrean_pending.popleft()
        try:
            t.id = self._query("INSERT INTO transaksi (tanggal, deskripsi, nominal, tipe, kategori, waktu) VALUES (?, ?, ?, ?, ?, ?)", 
                               (t.tanggal, t.deskripsi, t.nominal, t.tipe, t.kategori, t.waktu), ret_id=True)
            self.calc_saldo(t, 1); self.buku_besar_ll.append(t); self.riwayat_stack.append(t); return t
        except: self.antrean_pending.appendleft(t); return None

    def undo_stack(self):
        if not self.riwayat_stack: return None
        t = self.riwayat_stack.pop()
        # FIX: Logika pengecekan diperbaiki agar DELETE terdeteksi sukses
        if self._query("DELETE FROM transaksi WHERE id=?", (t.id,)):
            self.calc_saldo(t, -1); self.buku_besar_ll.remove_by_id(t.id); return t
        self.riwayat_stack.append(t); return None

    def update_item_buku_besar(self, obj, *args):
        self.calc_saldo(obj, -1)
        obj.tanggal, obj.deskripsi, obj.nominal, obj.tipe, obj.kategori = args
        self.calc_saldo(obj, 1)
        self._query("UPDATE transaksi SET tanggal=?, deskripsi=?, nominal=?, tipe=?, kategori=? WHERE id=?", (*args, obj.id))

    def hapus_item_buku_besar(self, obj):
        self._query("DELETE FROM transaksi WHERE id=?", (obj.id,))
        self.calc_saldo(obj, -1); self.buku_besar_ll.remove_by_id(obj.id)

    def calc_saldo(self, item, factor): 
        val = item.nominal if item.tipe == "PEMASUKAN" else -item.nominal
        self.saldo += val * factor