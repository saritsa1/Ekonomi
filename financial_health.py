# financial_health.py - VERSI LENGKAP DENGAN SEMUA METHOD

import sqlite3
import json
from datetime import datetime, timedelta
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
import os

@dataclass
class FinancialHealthScore:
    """Data class untuk skor kesehatan keuangan"""
    total_score: int
    components: Dict[str, int]
    category: str
    category_icon: str
    advice: List[str]
    month: str
    color_code: str
    has_data: bool  # Flag apakah ada data real

class FinancialHealthCalculator:
    """Kalkulator skor dengan data REAL saja"""
    
    def __init__(self, username: str):
        self.username = username
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Path ke database user (sama dengan yang digunakan app utama)
        self.finance_db = os.path.join(self.base_dir, f"database_keuangan_{username}.db")
        self.goals_db = os.path.join(self.base_dir, f"database_goals_{username}.db")
        
        print(f"✓ Financial Health untuk: {username}")
        print(f"  Database: {self.finance_db}")
    
    # ==================== UTILITY METHODS ====================
    
    def _get_days_in_month(self, bulan: int, tahun: int) -> int:
        """Hitung jumlah hari dalam bulan"""
        if bulan == 2:  # Februari
            if (tahun % 4 == 0 and tahun % 100 != 0) or (tahun % 400 == 0):
                return 29
            else:
                return 28
        elif bulan in [4, 6, 9, 11]:  # April, Juni, September, November
            return 30
        else:  # Januari, Maret, Mei, Juli, Agustus, Oktober, Desember
            return 31
    
    def _get_month_name(self, bulan: int) -> str:
        """Konversi angka bulan ke nama bulan"""
        months = [
            "Januari", "Februari", "Maret", "April", "Mei", "Juni",
            "Juli", "Agustus", "September", "Oktober", "November", "Desember"
        ]
        return months[bulan - 1] if 1 <= bulan <= 12 else f"Bulan {bulan}"
    
    # ==================== MAIN METHODS ====================
    
    def calculate_current_month_score(self) -> FinancialHealthScore:
        """Hitung skor untuk bulan berjalan dengan data REAL"""
        current_date = datetime.now()
        return self.calculate_monthly_score(current_date.month, current_date.year)
    
    def calculate_monthly_score(self, bulan: int, tahun: int) -> FinancialHealthScore:
        """
        Hitung skor untuk bulan tertentu
        HANYA menggunakan data REAL dari database
        """
        print(f"\n📊 Menghitung skor {bulan}/{tahun} dari DATA REAL...")
        
        # 1. Kumpulkan data REAL
        data = self._collect_real_data(bulan, tahun)
        
        # 2. Cek apakah ada data cukup untuk kalkulasi
        if not data['has_sufficient_data']:
            print("   ⚠️ Data tidak cukup untuk kalkulasi skor")
            return self._create_no_data_score(bulan, tahun)
        
        # 3. Hitung komponen dari data REAL
        components = self._calculate_all_components(data)
        
        # 4. Total skor
        total_score = sum(components.values())
        
        # 5. Kategori
        category, icon, color = self._determine_category(total_score)
        
        # 6. Saran berdasarkan data REAL
        advice = self._generate_personalized_advice(components, data)
        
        # 7. Nama bulan
        month_name = self._get_month_name(bulan)
        
        return FinancialHealthScore(
            total_score=total_score,
            components=components,
            category=category,
            category_icon=icon,
            advice=advice,
            month=f"{month_name} {tahun}",
            color_code=color,
            has_data=True
        )
    
    def _collect_real_data(self, bulan: int, tahun: int) -> Dict:
        """
        Kumpulkan data REAL dari database
        Return Dict dengan semua data yang diperlukan
        """
        data = {
            'has_sufficient_data': False,
            'pemasukan': 0,
            'pengeluaran': 0,
            'cicilan': 0,
            'tabungan_darurat': 0,
            'hari_aktif': 0,
            'total_hari': self._get_days_in_month(bulan, tahun),
            'goals_total': 0,
            'goals_completed': 0,
            'total_transactions': 0
        }
        
        try:
            # Cek apakah database ada dan bisa dibuka
            if not os.path.exists(self.finance_db):
                print(f"   ❌ Database tidak ditemukan: {self.finance_db}")
                return data
            
            # 1. Hitung total transaksi bulan ini
            conn = sqlite3.connect(self.finance_db)
            cursor = conn.cursor()
            
            bulan_str = f"{bulan:02d}"
            
            # Cek apakah tabel transaksi ada
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='transaksi'")
            if not cursor.fetchone():
                print("   ❌ Tabel 'transaksi' tidak ditemukan")
                conn.close()
                return data
            
            # 2. Hitung pemasukan dan pengeluaran REAL
            cursor.execute('''
                SELECT 
                    COALESCE(SUM(CASE WHEN tipe='PEMASUKAN' THEN nominal ELSE 0 END), 0) as pemasukan,
                    COALESCE(SUM(CASE WHEN tipe='PENGELUARAN' THEN nominal ELSE 0 END), 0) as pengeluaran,
                    COUNT(*) as total_transaksi
                FROM transaksi
                WHERE strftime('%m', tanggal) = ? 
                AND strftime('%Y', tanggal) = ?
            ''', (bulan_str, str(tahun)))
            
            result = cursor.fetchone()
            data['pemasukan'] = result[0] or 0
            data['pengeluaran'] = result[1] or 0
            data['total_transactions'] = result[2] or 0
            
            print(f"   ✅ Data transaksi bulan ini: {data['total_transactions']} transaksi")
            print(f"     - Pemasukan REAL: Rp {data['pemasukan']:,}")
            print(f"     - Pengeluaran REAL: Rp {data['pengeluaran']:,}")
            
            # 3. Hitung cicilan REAL (hanya jika ada kategori terkait)
            cursor.execute('''
                SELECT COALESCE(SUM(nominal), 0)
                FROM transaksi
                WHERE tipe='PENGELUARAN'
                AND (kategori LIKE '%cicilan%' 
                     OR kategori LIKE '%hutang%'
                     OR kategori LIKE '%kredit%'
                     OR kategori LIKE '%loan%'
                     OR kategori IN ('Cicilan', 'Hutang', 'Pinjaman'))
                AND strftime('%m', tanggal) = ? 
                AND strftime('%Y', tanggal) = ?
            ''', (bulan_str, str(tahun)))
            
            data['cicilan'] = cursor.fetchone()[0] or 0
            if data['cicilan'] > 0:
                print(f"     - Cicilan REAL: Rp {data['cicilan']:,}")
            
            # 4. Hitung hari aktif REAL
            cursor.execute('''
                SELECT COUNT(DISTINCT date(tanggal))
                FROM transaksi
                WHERE strftime('%m', tanggal) = ? 
                AND strftime('%Y', tanggal) = ?
            ''', (bulan_str, str(tahun)))
            
            data['hari_aktif'] = cursor.fetchone()[0] or 0
            print(f"     - Hari aktif REAL: {data['hari_aktif']} hari")
            
            # 5. Hitung tabungan darurat REAL (rata-rata surplus 3 bulan terakhir)
            data['tabungan_darurat'] = self._calculate_real_emergency_fund(cursor, bulan, tahun)
            if data['tabungan_darurat'] > 0:
                print(f"     - Estimasi dana darurat REAL: Rp {data['tabungan_darurat']:,}")
            
            conn.close()
            
            # 6. Ambil data goals REAL
            data['goals_total'], data['goals_completed'] = self._get_real_goals_progress()
            if data['goals_total'] > 0:
                print(f"     - Goals: {data['goals_completed']}/{data['goals_total']} tercapai")
            
            # 7. Tentukan apakah data cukup untuk kalkulasi
            # Minimal perlu ada transaksi atau goals
            if data['total_transactions'] > 0 or data['goals_total'] > 0:
                data['has_sufficient_data'] = True
                print("   ✅ Data REAL cukup untuk kalkulasi")
            else:
                print("   ⚠️ Data REAL tidak cukup (belum ada transaksi)")
            
        except sqlite3.Error as e:
            print(f"   ❌ Error database: {e}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        return data
    
    def _calculate_real_emergency_fund(self, cursor, bulan: int, tahun: int) -> float:
        """Hitung dana darurat REAL dari data historis"""
        try:
            # Hitung surplus (pemasukan - pengeluaran) untuk 3 bulan terakhir
            cursor.execute('''
                WITH bulan_terakhir AS (
                    SELECT DISTINCT strftime('%Y-%m', tanggal) as bulan
                    FROM transaksi
                    WHERE date(tanggal) >= date(?, '-3 months')
                    ORDER BY bulan DESC
                    LIMIT 3
                )
                SELECT 
                    COALESCE(AVG(
                        (SELECT COALESCE(SUM(CASE WHEN tipe='PEMASUKAN' THEN nominal ELSE 0 END), 0)
                         FROM transaksi t2 
                         WHERE strftime('%Y-%m', t2.tanggal) = bulan_terakhir.bulan) -
                        (SELECT COALESCE(SUM(CASE WHEN tipe='PENGELUARAN' THEN nominal ELSE 0 END), 0)
                         FROM transaksi t3 
                         WHERE strftime('%Y-%m', t3.tanggal) = bulan_terakhir.bulan)
                    ), 0) * 3
                FROM bulan_terakhir
            ''', (f"{tahun}-{bulan:02d}-01",))
            
            result = cursor.fetchone()
            emergency_fund = max(result[0] or 0, 0)
            
            return emergency_fund
            
        except Exception as e:
            print(f"   ⚠️ Error hitung dana darurat: {e}")
            return 0
    
    def _get_real_goals_progress(self) -> Tuple[int, int]:
        """Ambil data goals REAL"""
        try:
            if not os.path.exists(self.goals_db):
                return 0, 0
            
            conn = sqlite3.connect(self.goals_db)
            cursor = conn.cursor()
            
            # Cek apakah tabel goals ada
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='goals'")
            if not cursor.fetchone():
                conn.close()
                return 0, 0
            
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_goals,
                    SUM(CASE WHEN progress >= target THEN 1 ELSE 0 END) as completed_goals
                FROM goals
            ''')
            
            result = cursor.fetchone()
            conn.close()
            
            total = result[0] or 0
            completed = result[1] or 0
            
            return total, completed
            
        except Exception as e:
            print(f"   ⚠️ Error baca goals: {e}")
            return 0, 0
    
    def _create_no_data_score(self, bulan: int, tahun: int) -> FinancialHealthScore:
        """Buat skor khusus ketika tidak ada data"""
        month_name = self._get_month_name(bulan)
        
        return FinancialHealthScore(
            total_score=0,
            components={
                'savings_ratio': 0,
                'emergency_fund': 0,
                'debt_ratio': 0,
                'consistency': 0,
                'goals': 0
            },
            category="BELUM ADA DATA",
            category_icon="📭",
            advice=[
                "Mulai dengan mencatat transaksi pertama",
                "Tambahkan pemasukan dan pengeluaran Anda",
                "Set goals/tabungan untuk mulai tracking"
            ],
            month=f"{month_name} {tahun}",
            color_code="#64748b",  # Abu-abu
            has_data=False
        )
    
    def _calculate_all_components(self, data: Dict) -> Dict[str, int]:
        """Hitung semua komponen dari data REAL"""
        components = {}
        
        # 1. Rasio Tabungan (hanya jika ada pemasukan)
        components['savings_ratio'] = self._calculate_savings_score(
            data['pemasukan'], data['pengeluaran'])
        
        # 2. Emergency Fund (hanya jika ada pengeluaran)
        components['emergency_fund'] = self._calculate_emergency_score(
            data['tabungan_darurat'], data['pengeluaran'])
        
        # 3. Debt Ratio (hanya jika ada pemasukan)
        components['debt_ratio'] = self._calculate_debt_score(
            data['pemasukan'], data['cicilan'])
        
        # 4. Konsistensi (selalu ada minimal 0)
        components['consistency'] = self._calculate_consistency_score(
            data['hari_aktif'], data['total_hari'])
        
        # 5. Goals Achievement
        components['goals'] = self._calculate_goals_score(
            data['goals_total'], data['goals_completed'])
        
        return components
    
    def _calculate_savings_score(self, pemasukan: float, pengeluaran: float) -> int:
        """Hitung skor untuk rasio tabungan - REAL DATA"""
        if pemasukan == 0:
            return 0  # Tidak ada pemasukan, tidak bisa hitung
        
        tabungan = pemasukan - pengeluaran
        rasio = (tabungan / pemasukan) * 100
        
        if tabungan < 0:  # Defisit
            return 0
        elif rasio >= 20: return 30
        elif rasio >= 15: return 25
        elif rasio >= 10: return 20
        elif rasio >= 5:  return 15
        elif rasio > 0:   return 10
        elif rasio == 0:  return 5
        else:             return 0
    
    def _calculate_emergency_score(self, tabungan_darurat: float, pengeluaran_bulanan: float) -> int:
        """Hitung skor untuk emergency fund - REAL DATA"""
        if pengeluaran_bulanan <= 0:
            return 0  # Tidak ada pengeluaran, tidak relevan
        
        bulan_bertahan = tabungan_darurat / pengeluaran_bulanan
        
        if bulan_bertahan >= 6:   return 25
        elif bulan_bertahan >= 3: return 20
        elif bulan_bertahan >= 1: return 15
        elif bulan_bertahan > 0:  return 10
        else:                     return 0
    
    def _calculate_debt_score(self, pemasukan: float, cicilan: float) -> int:
        """Hitung skor untuk rasio hutang - REAL DATA"""
        if pemasukan == 0:
            if cicilan > 0:
                return 0  # Ada cicilan tapi tidak ada pemasukan = bahaya
            return 5  # Tidak ada pemasukan dan tidak ada cicilan
        
        rasio = (cicilan / pemasukan) * 100
        
        if cicilan == 0:    return 20  # Tidak ada hutang = baik
        elif rasio <= 10:   return 18
        elif rasio <= 20:   return 15
        elif rasio <= 30:   return 10
        elif rasio <= 40:   return 5
        else:               return 0
    
    def _calculate_consistency_score(self, hari_aktif: int, total_hari: int) -> int:
        """Hitung skor untuk konsistensi - REAL DATA"""
        if total_hari < 7:  # Kurang dari seminggu
            return max(hari_aktif * 2, 0)  # Bonus untuk hari aktif
        
        rasio = (hari_aktif / total_hari) * 100
        
        if rasio >= 90:   return 15
        elif rasio >= 70: return 12
        elif rasio >= 50: return 9
        elif rasio >= 30: return 6
        elif rasio > 0:   return 3
        else:             return 0
    
    def _calculate_goals_score(self, total_goals: int, completed_goals: int) -> int:
        """Hitung skor untuk pencapaian goals - REAL DATA"""
        if total_goals == 0:
            return 0  # Tidak ada goals = 0 poin (bukan 5 seperti sebelumnya)
        
        rasio = (completed_goals / total_goals) * 100
        
        if rasio >= 80:   return 10
        elif rasio >= 60: return 8
        elif rasio >= 40: return 6
        elif rasio >= 20: return 4
        elif rasio > 0:   return 2
        else:             return 0
    
    def _determine_category(self, total_score: int) -> Tuple[str, str, str]:
        """Tentukan kategori berdasarkan total skor"""
        if total_score >= 90:
            return "FINANCIAL NINJA", "🥷", "#00C853"
        elif total_score >= 80:
            return "MONEY SAMURAI", "⚔️", "#4CAF50"
        elif total_score >= 70:
            return "FINANCE STUDENT", "📚", "#8BC34A"
        elif total_score >= 60:
            return "MONEY LEARNER", "🧑‍🎓", "#FFC107"
        elif total_score >= 50:
            return "FINANCIAL CHECK-UP", "🏥", "#FF9800"
        elif total_score > 0:
            return "BEGINNER", "🌱", "#FF5722"
        else:
            return "NO DATA", "📭", "#64748b"
    
    def _generate_personalized_advice(self, components: Dict, data: Dict) -> List[str]:
        """Generate saran berdasarkan data REAL"""
        advice = []
        
        # Jika tidak ada data transaksi
        if data['total_transactions'] == 0:
            advice.append("📝 Mulai catat transaksi pertama Anda di aplikasi")
            advice.append("💰 Tambahkan pemasukan (gaji, freelance, dll)")
            advice.append("💸 Catat pengeluaran harian Anda")
            return advice[:3]
        
        # Urutkan komponen dari terendah
        sorted_components = sorted(components.items(), key=lambda x: x[1])
        
        for component_name, score in sorted_components[:2]:
            if component_name == 'savings_ratio' and score < 20:
                if data['pemasukan'] > 0:
                    rasio = ((data['pemasukan'] - data['pengeluaran']) / data['pemasukan'] * 100)
                    if rasio < 0:
                        advice.append(f"⚠️ DEFISIT! Pengeluaran lebih besar dari pemasukan")
                    else:
                        advice.append(f"💰 Tingkatkan tabungan ({rasio:.1f}% → target 10%+)")
                else:
                    advice.append("💰 Tambahkan sumber pemasukan untuk mulai menabung")
                
            elif component_name == 'emergency_fund' and score < 15:
                if data['pengeluaran'] > 0:
                    bulan = data['tabungan_darurat'] / data['pengeluaran']
                    advice.append(f"🛡️ Dana darurat: {bulan:.1f} bulan (target: 3-6 bulan)")
                else:
                    advice.append("🛡️ Mulai bangun dana darurat untuk kondisi tak terduga")
                
            elif component_name == 'debt_ratio' and score < 15:
                if data['pemasukan'] > 0:
                    rasio = (data['cicilan'] / data['pemasukan'] * 100)
                    advice.append(f"⚖️ Rasio hutang {rasio:.1f}% (ideal <20%)")
                elif data['cicilan'] > 0:
                    advice.append("⚠️ Ada cicilan tapi belum ada pemasukan tercatat")
                
            elif component_name == 'consistency' and score < 9:
                rasio = (data['hari_aktif'] / data['total_hari'] * 100)
                advice.append(f"📝 Konsistensi: {data['hari_aktif']} hari ({rasio:.1f}%)")
                
            elif component_name == 'goals' and score < 6:
                if data['goals_total'] > 0:
                    rasio = (data['goals_completed'] / data['goals_total'] * 100)
                    advice.append(f"🎯 Goals: {rasio:.1f}% tercapai")
                else:
                    advice.append("🎯 Buat goals/tabungan untuk motivasi finansial")
        
        # Tambahkan saran umum berdasarkan total transaksi
        if data['total_transactions'] < 10:
            advice.append("📈 Tambah frekuensi pencatatan untuk data lebih akurat")
        
        if len(advice) == 0 and data['total_transactions'] > 0:
            advice.append("🌟 Pertahankan kebiasaan mencatat keuangan Anda")
        
        return advice[:3]
    
    def get_monthly_stats(self, bulan: int, tahun: int) -> Dict:
        """Ambil statistik bulanan REAL untuk display"""
        stats = {
            'pemasukan': 0,
            'pengeluaran': 0,
            'saldo': 0,
            'transaksi_count': 0,
            'top_categories': [],
            'avg_daily': 0
        }
        
        try:
            if os.path.exists(self.finance_db):
                conn = sqlite3.connect(self.finance_db)
                cursor = conn.cursor()
                
                bulan_str = f"{bulan:02d}"
                
                # Hitung statistik dasar
                cursor.execute('''
                    SELECT 
                        COALESCE(SUM(CASE WHEN tipe='PEMASUKAN' THEN nominal ELSE 0 END), 0),
                        COALESCE(SUM(CASE WHEN tipe='PENGELUARAN' THEN nominal ELSE 0 END), 0),
                        COUNT(*)
                    FROM transaksi
                    WHERE strftime('%m', tanggal) = ? AND strftime('%Y', tanggal) = ?
                ''', (bulan_str, str(tahun)))
                
                result = cursor.fetchone()
                stats['pemasukan'] = result[0] or 0
                stats['pengeluaran'] = result[1] or 0
                stats['saldo'] = stats['pemasukan'] - stats['pengeluaran']
                stats['transaksi_count'] = result[2] or 0
                
                # Hitung rata-rata harian (butuh data hari aktif)
                data = self._collect_real_data(bulan, tahun)
                if stats['transaksi_count'] > 0 and data['hari_aktif'] > 0:
                    stats['avg_daily'] = stats['pengeluaran'] / data['hari_aktif']
                
                # Ambil top 3 kategori pengeluaran
                cursor.execute('''
                    SELECT kategori, SUM(nominal) as total
                    FROM transaksi
                    WHERE tipe='PENGELUARAN'
                    AND strftime('%m', tanggal) = ? 
                    AND strftime('%Y', tanggal) = ?
                    GROUP BY kategori
                    ORDER BY total DESC
                    LIMIT 3
                ''', (bulan_str, str(tahun)))
                
                stats['top_categories'] = cursor.fetchall()
                
                conn.close()
                
        except Exception as e:
            print(f"Error get stats: {e}")
        
        return stats

# ==================== GUI REAL DATA ====================

class FinancialHealthGUI:
    """GUI khusus untuk data REAL"""
    
    def __init__(self, parent, username: str):
        self.parent = parent
        self.username = username
        self.calculator = FinancialHealthCalculator(username)
        
        # Warna tema
        self.COLORS = {
            'bg': '#0f172a',
            'surface': '#1e293b',
            'surface_light': '#334155',
            'text': '#f8fafc',
            'text_secondary': '#94a3b8',
            'primary': '#4361ee',
            'success': '#06d6a0',
            'warning': '#f59e0b',
            'danger': '#ef476f',
            'info': '#64748b',
            'white': '#FFFFFF'
        }
    
    def show_dashboard(self):
        """Tampilkan dashboard dengan data REAL"""
        try:
            import customtkinter as ctk
            
            # Hitung skor dengan data REAL
            score = self.calculator.calculate_current_month_score()
            
            # Buat window
            self.window = ctk.CTkToplevel(self.parent)
            self.window.title(f"Financial Health - {self.username}")
            self.window.geometry("600x700")
            self.window.resizable(True, True)
            
            # Tampilkan UI berdasarkan apakah ada data
            if score.has_data:
                self._create_real_data_ui(score)
            else:
                self._create_no_data_ui(score)
            
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
    
    def _create_real_data_ui(self, score: FinancialHealthScore):
        """Buat UI untuk data REAL"""
        import customtkinter as ctk
        
        # Main scrollable frame
        main_scroll = ctk.CTkScrollableFrame(
            self.window,
            fg_color=self.COLORS['bg'],
            width=580,
            height=680
        )
        main_scroll.pack(fill="both", expand=True, padx=5, pady=5)
        
        # HEADER
        header_frame = ctk.CTkFrame(main_scroll, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            header_frame,
            text="🏥 FINANCIAL HEALTH SCORE",
            font=("Arial", 22, "bold"),
            text_color=self.COLORS['text']
        ).pack(pady=(10, 5))
        
        ctk.CTkLabel(
            header_frame,
            text=f"Laporan {score.month} • Data REAL",
            font=("Arial", 14),
            text_color=self.COLORS['text_secondary']
        ).pack()
        
        # SCORE CARD
        score_card = ctk.CTkFrame(
            main_scroll,
            fg_color=score.color_code,
            corner_radius=12,
            height=140
        )
        score_card.pack(fill="x", pady=(0, 25), padx=20)
        score_card.pack_propagate(False)
        
        score_content = ctk.CTkFrame(score_card, fg_color="transparent")
        score_content.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(
            score_content,
            text=f"{score.total_score}",
            font=("Arial", 52, "bold"),
            text_color=self.COLORS['white']
        ).pack()
        
        ctk.CTkLabel(
            score_content,
            text="OUT OF 100 • DATA REAL",
            font=("Arial", 12),
            text_color=self.COLORS['white']
        ).pack(pady=(0, 5))
        
        ctk.CTkLabel(
            score_content,
            text=f"{score.category_icon} {score.category}",
            font=("Arial", 16, "bold"),
            text_color=self.COLORS['white']
        ).pack()
        
        # KOMPONEN DETAIL
        ctk.CTkLabel(
            main_scroll,
            text="📊 DETAIL KOMPONEN (DATA REAL)",
            font=("Arial", 18, "bold"),
            text_color=self.COLORS['text']
        ).pack(anchor="w", padx=25, pady=(0, 15))
        
        # Frame komponen
        components_frame = ctk.CTkFrame(
            main_scroll,
            fg_color=self.COLORS['surface'],
            corner_radius=10
        )
        components_frame.pack(fill="x", padx=20, pady=(0, 25))
        
        # Data komponen
        components_data = [
            ("💰 Rasio Tabungan", score.components['savings_ratio'], 30),
            ("🛡️ Dana Darurat", score.components['emergency_fund'], 25),
            ("⚖️ Rasio Hutang", score.components['debt_ratio'], 20),
            ("📝 Konsistensi", score.components['consistency'], 15),
            ("🎯 Goals", score.components['goals'], 10)
        ]
        
        for i, (name, value, max_val) in enumerate(components_data):
            comp_frame = ctk.CTkFrame(
                components_frame,
                fg_color=self.COLORS['surface_light'] if i % 2 == 0 else self.COLORS['surface'],
                corner_radius=8
            )
            comp_frame.pack(fill="x", padx=10, pady=6)
            
            # Nama
            ctk.CTkLabel(
                comp_frame,
                text=name,
                font=("Arial", 13, "bold"),
                text_color=self.COLORS['text']
            ).pack(side="left", padx=15, pady=10)
            
            # Nilai
            color = self._get_score_color(value, max_val)
            ctk.CTkLabel(
                comp_frame,
                text=f"{value}/{max_val}",
                font=("Arial", 13, "bold"),
                text_color=color
            ).pack(side="right", padx=15)
            
            # Progress bar
            progress = ctk.CTkProgressBar(
                comp_frame,
                width=120,
                height=6
            )
            progress.set(value / max_val if max_val > 0 else 0)
            progress.configure(progress_color=color)
            progress.pack(side="right", padx=(0, 10))
        
        # STATS REAL
        current_date = datetime.now()
        stats = self.calculator.get_monthly_stats(
            current_date.month, current_date.year
        )
        
        ctk.CTkLabel(
            main_scroll,
            text="📈 STATISTIK BULAN INI",
            font=("Arial", 18, "bold"),
            text_color=self.COLORS['text']
        ).pack(anchor="w", padx=25, pady=(0, 15))
        
        # Frame stats
        stats_frame = ctk.CTkFrame(
            main_scroll,
            fg_color=self.COLORS['surface'],
            corner_radius=10
        )
        stats_frame.pack(fill="x", padx=20, pady=(0, 25))
        
        # Grid stats
        stats_grid = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_grid.pack(fill="x", padx=15, pady=15)
        
        stats_items = [
            ("Total Transaksi", f"{stats['transaksi_count']} transaksi"),
            ("Total Pemasukan", f"Rp {stats['pemasukan']:,}"),
            ("Total Pengeluaran", f"Rp {stats['pengeluaran']:,}"),
            ("Saldo Bulan Ini", f"Rp {stats['saldo']:,}")
        ]
        
        for i, (label, value) in enumerate(stats_items):
            row = i // 2
            col = i % 2
            
            stat_card = ctk.CTkFrame(
                stats_grid,
                fg_color=self.COLORS['surface_light'],
                corner_radius=8,
                width=260,
                height=70
            )
            stat_card.grid(row=row, column=col, padx=5, pady=5)
            stat_card.pack_propagate(False)
            
            ctk.CTkLabel(
                stat_card,
                text=label,
                font=("Arial", 12),
                text_color=self.COLORS['text_secondary']
            ).pack(anchor="w", padx=15, pady=(10, 0))
            
            ctk.CTkLabel(
                stat_card,
                text=value,
                font=("Arial", 13, "bold"),
                text_color=self.COLORS['text']
            ).pack(anchor="w", padx=15, pady=(2, 10))
        
        stats_grid.columnconfigure(0, weight=1)
        stats_grid.columnconfigure(1, weight=1)
        
        # SARAN
        ctk.CTkLabel(
            main_scroll,
            text="💡 SARAN BERDASARKAN DATA ANDA",
            font=("Arial", 18, "bold"),
            text_color=self.COLORS['text']
        ).pack(anchor="w", padx=25, pady=(0, 15))
        
        advice_frame = ctk.CTkFrame(
            main_scroll,
            fg_color=self.COLORS['surface'],
            corner_radius=10
        )
        advice_frame.pack(fill="x", padx=20, pady=(0, 25))
        
        for i, advice in enumerate(score.advice):
            advice_item = ctk.CTkFrame(
                advice_frame,
                fg_color=self.COLORS['surface_light'] if i % 2 == 0 else self.COLORS['surface'],
                corner_radius=8
            )
            advice_item.pack(fill="x", padx=10, pady=8)
            
            ctk.CTkLabel(
                advice_item,
                text=f"{i+1}. {advice}",
                font=("Arial", 13),
                text_color=self.COLORS['text'],
                wraplength=450,
                justify="left"
            ).pack(padx=15, pady=10)
        
        # FOOTER
        footer_frame = ctk.CTkFrame(main_scroll, fg_color="transparent")
        footer_frame.pack(fill="x", padx=20, pady=(10, 30))
        
        ctk.CTkButton(
            footer_frame,
            text="🔄 Perbarui Data",
            command=self._refresh_dashboard,
            fg_color=self.COLORS['primary'],
            hover_color="#3a56d4",
            height=40,
            font=("Arial", 14, "bold")
        ).pack(fill="x")
        
        ctk.CTkLabel(
            footer_frame,
            text="ℹ️ Semua data diambil dari database transaksi Anda",
            font=("Arial", 11),
            text_color=self.COLORS['text_secondary']
        ).pack(pady=(10, 0))
    
    def _create_no_data_ui(self, score: FinancialHealthScore):
        """UI ketika belum ada data"""
        import customtkinter as ctk
        
        main_frame = ctk.CTkFrame(
            self.window,
            fg_color=self.COLORS['bg']
        )
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Icon besar
        ctk.CTkLabel(
            main_frame,
            text="📭",
            font=("Arial", 72),
            text_color=self.COLORS['text_secondary']
        ).pack(pady=(50, 20))
        
        # Judul
        ctk.CTkLabel(
            main_frame,
            text="BELUM ADA DATA TRANSAKSI",
            font=("Arial", 24, "bold"),
            text_color=self.COLORS['text']
        ).pack(pady=(0, 10))
        
        # Pesan
        ctk.CTkLabel(
            main_frame,
            text="Financial Health Score membutuhkan data transaksi real",
            font=("Arial", 14),
            text_color=self.COLORS['text_secondary']
        ).pack(pady=(0, 30))
        
        # Saran
        ctk.CTkLabel(
            main_frame,
            text="Untuk mulai gunakan:",
            font=("Arial", 16, "bold"),
            text_color=self.COLORS['text']
        ).pack(pady=(0, 10))
        
        for i, advice in enumerate(score.advice, 1):
            ctk.CTkLabel(
                main_frame,
                text=f"{i}. {advice}",
                font=("Arial", 13),
                text_color=self.COLORS['text_secondary']
            ).pack(pady=2)
        
        # Tombol
        ctk.CTkButton(
            main_frame,
            text="Kembali ke Aplikasi Utama",
            command=self.window.destroy,
            fg_color=self.COLORS['primary'],
            hover_color="#3a56d4",
            height=40,
            font=("Arial", 14)
        ).pack(pady=50)
    
    def _get_score_color(self, value: int, max_val: int):
        """Tentukan warna berdasarkan persentase"""
        if max_val == 0:
            return self.COLORS['text_secondary']
        
        percentage = (value / max_val) * 100
        
        if percentage >= 70:
            return self.COLORS['success']
        elif percentage >= 40:
            return self.COLORS['warning']
        else:
            return self.COLORS['danger']
    
    def _refresh_dashboard(self):
        """Refresh data dan UI"""
        self.window.destroy()
        self.show_dashboard()

# ==================== TEST ====================

if __name__ == "__main__":
    print("Testing Financial Health REAL DATA...")
    
    calculator = FinancialHealthCalculator("wira")  # Ganti dengan username Anda
    score = calculator.calculate_current_month_score()
    
    print("\n" + "="*60)
    print(f"Skor: {score.total_score}/100")
    print(f"Kategori: {score.category}")
    print(f"Ada Data: {score.has_data}")
    print("\nKomponen:")
    for name, value in score.components.items():
        print(f"  {name}: {value}")
    print("\nSaran:")
    for i, advice in enumerate(score.advice, 1):
        print(f"  {i}. {advice}")
    print("="*60)