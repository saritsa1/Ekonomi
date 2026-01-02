# goals.py - PERBAIKAN LENGKAP
import customtkinter as ctk
from tkinter import messagebox
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Goal:
    def __init__(self, id, nama_goal, target, progress=0):
        self.id = id
        self.nama = nama_goal
        self.target = target
        self.progress = progress

class GoalsBackend:
    def __init__(self, username):
        self.username = username
        db_path = os.path.join(BASE_DIR, f"database_goals_{username}.db")
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        
        # Buat tabel jika belum ada
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama_goal TEXT,
                target INTEGER,
                progress INTEGER DEFAULT 0
            )
        ''')
        self.conn.commit()
        self.load_goals()
        
        print(f"GoalsBackend initialized for user: {username}")
        print(f"Database path: {db_path}")

    def load_goals(self):
        self.goals = []
        try:
            rows = self.cursor.execute("SELECT * FROM goals").fetchall()
            print(f"Loaded {len(rows)} goals from database")
            for r in rows:
                self.goals.append(Goal(r[0], r[1], r[2], r[3]))
                print(f"  - Goal: {r[1]}, Target: {r[2]}, Progress: {r[3]}")
        except Exception as e:
            print(f"Error loading goals: {e}")

    def add_goal(self, nama_goal, target):
        try:
            self.cursor.execute(
                "INSERT INTO goals (nama_goal, target) VALUES (?, ?)", 
                (nama_goal, target)
            )
            self.conn.commit()
            print(f"Added goal: {nama_goal}, Target: {target}")
            self.load_goals()
            return self.cursor.lastrowid
        except Exception as e:
            print(f"Error adding goal: {e}")
            return None

    def update_progress(self, gid, amount):
        try:
            self.cursor.execute(
                "UPDATE goals SET progress = progress + ? WHERE id = ?", 
                (amount, gid)
            )
            self.conn.commit()
            print(f"Updated progress for goal {gid} by {amount}")
            self.load_goals()
        except Exception as e:
            print(f"Error updating progress: {e}")

    def delete_goal(self, gid):
        try:
            self.cursor.execute("DELETE FROM goals WHERE id=?", (gid,))
            self.conn.commit()
            print(f"Deleted goal {gid}")
            self.load_goals()
        except Exception as e:
            print(f"Error deleting goal: {e}")

    def __del__(self):
        if hasattr(self, 'conn'):
            self.conn.close()

class GoalsGUI(ctk.CTkToplevel):
    def __init__(self, parent, backend):
        super().__init__(parent)
        self.backend = backend
        self.title(f"Goals / Tabungan - {backend.username}")
        self.geometry("500x600")
        
        # Atur agar muncul di atas window parent
        self.transient(parent)
        self.grab_set()
        
        print(f"GoalsGUI opened for {backend.username}")
        print(f"Number of goals: {len(backend.goals)}")
        
        self.setup_ui()
        self.refresh_goals()

    def setup_ui(self):
        # Main container
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Title
        title_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        title_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(
            title_frame, 
            text="📈 Goals / Tabungan", 
            font=("Arial", 18, "bold")
        ).pack(side="left")
        
        # Add goal section
        add_frame = ctk.CTkFrame(main_frame, corner_radius=8)
        add_frame.pack(fill="x", pady=(0, 10), padx=5)
        
        ctk.CTkLabel(add_frame, text="Tambah Goal Baru", font=("Arial", 14, "bold")).pack(pady=(10, 5))
        
        # Nama goal
        ctk.CTkLabel(add_frame, text="Nama Goal:").pack(anchor="w", padx=15, pady=(5, 0))
        self.ent_nama = ctk.CTkEntry(add_frame, placeholder_text="Contoh: Tabungan Liburan")
        self.ent_nama.pack(fill="x", padx=15, pady=(0, 10))
        
        # Target
        ctk.CTkLabel(add_frame, text="Target (Rp):").pack(anchor="w", padx=15)
        self.ent_target = ctk.CTkEntry(add_frame, placeholder_text="Contoh: 1000000")
        self.ent_target.pack(fill="x", padx=15, pady=(0, 10))
        
        # Button tambah
        btn_tambah = ctk.CTkButton(
            add_frame, 
            text="➕ Tambah Goal", 
            command=self.add_goal,
            fg_color="#06d6a0",
            hover_color="#05b889"
        )
        btn_tambah.pack(pady=(0, 10), padx=15, fill="x")
        
        # Goals list section
        ctk.CTkLabel(main_frame, text="Daftar Goals", font=("Arial", 14, "bold")).pack(anchor="w", padx=5, pady=(10, 5))
        
        # Scrollable frame untuk goals
        self.frm_goals = ctk.CTkScrollableFrame(
            main_frame, 
            height=300,
            fg_color="#1e293b",
            corner_radius=8
        )
        self.frm_goals.pack(fill="both", expand=True, padx=5, pady=(0, 10))
        
        # Status label jika kosong
        self.lbl_kosong = ctk.CTkLabel(
            self.frm_goals, 
            text="Belum ada goals.\nTambahkan goal baru di atas!",
            text_color="#94a3b8",
            font=("Arial", 12),
            justify="center"
        )

    def add_goal(self):
        nama = self.ent_nama.get().strip()
        target_str = self.ent_target.get().strip()
        
        if not nama:
            messagebox.showerror("Error", "Nama goal tidak boleh kosong!")
            return
            
        if not target_str:
            messagebox.showerror("Error", "Target tidak boleh kosong!")
            return
            
        try:
            target = int(target_str)
            if target <= 0:
                messagebox.showerror("Error", "Target harus lebih dari 0!")
                return
        except ValueError:
            messagebox.showerror("Error", "Target harus angka!")
            return
        
        # Add to backend
        self.backend.add_goal(nama, target)
        
        # Clear inputs
        self.ent_nama.delete(0, "end")
        self.ent_target.delete(0, "end")
        
        # Refresh display
        self.refresh_goals()
        
        messagebox.showinfo("Sukses", f"Goal '{nama}' berhasil ditambahkan!")

    def refresh_goals(self):
        # Hapus semua widget di frame
        for widget in self.frm_goals.winfo_children():
            widget.destroy()
        
        print(f"Refreshing goals, count: {len(self.backend.goals)}")
        
        # Jika tidak ada goals, tampilkan pesan
        if not self.backend.goals:
            self.lbl_kosong = ctk.CTkLabel(
                self.frm_goals, 
                text="Belum ada goals.\nTambahkan goal baru di atas!",
                text_color="#94a3b8",
                font=("Arial", 12),
                justify="center"
            )
            self.lbl_kosong.pack(expand=True, pady=50)
            return
        
        # Tampilkan setiap goal
        for g in self.backend.goals:
            self.create_goal_widget(g)
    
    def create_goal_widget(self, goal):
        # Frame untuk goal
        frame = ctk.CTkFrame(
            self.frm_goals, 
            corner_radius=8,
            fg_color="#334155",
            border_width=1,
            border_color="#475569"
        )
        frame.pack(fill="x", pady=5, padx=5)
        
        # Progress percentage
        percentage = (goal.progress / goal.target * 100) if goal.target > 0 else 0
        
        # Header dengan nama goal
        header_frame = ctk.CTkFrame(frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=(10, 5))
        
        ctk.CTkLabel(
            header_frame, 
            text=goal.nama,
            font=("Arial", 14, "bold")
        ).pack(side="left")
        
        ctk.CTkLabel(
            header_frame,
            text=f"{percentage:.1f}%",
            font=("Arial", 12, "bold"),
            text_color="#06d6a0" if percentage >= 100 else "#f8fafc"
        ).pack(side="right")
        
        # Progress bar
        progress_bar = ctk.CTkProgressBar(frame, height=10)
        progress_bar.set(min(goal.progress / goal.target, 1) if goal.target > 0 else 0)
        
        # Warna progress bar
        if percentage >= 100:
            progress_bar.configure(progress_color="#06d6a0")
        elif percentage >= 50:
            progress_bar.configure(progress_color="#3a86ff")
        else:
            progress_bar.configure(progress_color="#ff6b6b")
            
        progress_bar.pack(fill="x", padx=10, pady=5)
        
        # Info target dan progress
        info_frame = ctk.CTkFrame(frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=10, pady=(0, 5))
        
        ctk.CTkLabel(
            info_frame,
            text=f"Rp {goal.progress:,} / Rp {goal.target:,}",
            font=("Arial", 11, "bold")
        ).pack(side="left")
        
        sisa = goal.target - goal.progress
        if sisa > 0:
            ctk.CTkLabel(
                info_frame,
                text=f"Sisa: Rp {sisa:,}",
                font=("Arial", 10),
                text_color="#94a3b8"
            ).pack(side="right")
        
        # Button frame
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        # Button tambah progress
        ctk.CTkButton(
            btn_frame,
            text="➕ Tambah",
            width=80,
            height=30,
            command=lambda gid=goal.id: self.add_progress_popup(gid),
            fg_color="#3a86ff",
            hover_color="#2a76ef"
        ).pack(side="left", padx=(0, 5))
        
        # Button hapus
        ctk.CTkButton(
            btn_frame,
            text="🗑️ Hapus",
            width=80,
            height=30,
            command=lambda gid=goal.id: self.delete_goal(gid),
            fg_color="#ef476f",
            hover_color="#df376f"
        ).pack(side="right")
    
    def add_progress_popup(self, gid):
        popup = ctk.CTkToplevel(self)
        popup.title("Tambah Progress")
        popup.geometry("300x180")
        popup.transient(self)
        popup.grab_set()
        
        # Center the popup
        popup.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - (300 // 2)
        y = self.winfo_y() + (self.winfo_height() // 2) - (180 // 2)
        popup.geometry(f"+{x}+{y}")
        
        ctk.CTkLabel(
            popup, 
            text="Jumlah yang ditambahkan (Rp):",
            font=("Arial", 12)
        ).pack(pady=(20, 5))
        
        entry = ctk.CTkEntry(popup, placeholder_text="Masukkan nominal")
        entry.pack(pady=10, padx=20, fill="x")
        entry.focus_set()
        
        def on_ok():
            try:
                amount = int(entry.get())
                if amount <= 0:
                    messagebox.showerror("Error", "Nominal harus lebih dari 0!")
                    return
                
                self.backend.update_progress(gid, amount)
                self.refresh_goals()
                popup.destroy()
                messagebox.showinfo("Sukses", f"Berhasil menambah Rp {amount:,}")
            except ValueError:
                messagebox.showerror("Error", "Masukkan angka yang valid!")
        
        def on_cancel():
            popup.destroy()
        
        btn_frame = ctk.CTkFrame(popup, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="Batal",
            command=on_cancel,
            fg_color="#64748b",
            hover_color="#475569"
        ).pack(side="left", expand=True, padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Tambah",
            command=on_ok,
            fg_color="#06d6a0",
            hover_color="#05b889"
        ).pack(side="right", expand=True, padx=5)
        
        # Bind Enter key
        popup.bind("<Return>", lambda e: on_ok())
    
    def delete_goal(self, gid):
        # Konfirmasi penghapusan
        confirm = messagebox.askyesno(
            "Konfirmasi",
            "Apakah Anda yakin ingin menghapus goal ini?\nData yang dihapus tidak dapat dikembalikan."
        )
        
        if confirm:
            self.backend.delete_goal(gid)
            self.refresh_goals()
            messagebox.showinfo("Sukses", "Goal berhasil dihapus!")

if __name__ == "__main__":
    # Untuk testing
    app = ctk.CTk()
    backend = GoalsBackend("test_user")
    gui = GoalsGUI(app, backend)
    app.mainloop()