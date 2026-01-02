import customtkinter as ctk
from tkcalendar import Calendar 
from datetime import datetime
from backend import FinanceBackend, KAT_PENGELUARAN, KAT_PEMASUKAN 
from financial_health import FinancialHealthGUI

# Warna tema minimalis
THEME = {
    "primary": "#4361ee",
    "primary_dark": "#3a56d4",
    "success": "#06d6a0",
    "danger": "#ef476f",
    "bg": "#0f172a",
    "surface": "#1e293b",
    "surface_light": "#334155",
    "text": "#f8fafc",
    "text_secondary": "#94a3b8",
    "border": "#475569",
    "income": "#06d6a0",
    "expense": "#ef476f"
}

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

def open_manual_dropdown(parent, source, cb_ok):
    for w in parent.winfo_children():
        if isinstance(w, ctk.CTkToplevel) and getattr(w, "is_dropdown", False): 
            w.destroy()
    
    top = ctk.CTkToplevel(parent)
    top.is_dropdown = True
    top.transient(parent)
    top.overrideredirect(True)
    
    try: 
        top.geometry(f"300x320+{source.winfo_rootx()}+{source.winfo_rooty()+source.winfo_height()+5}")
    except: 
        top.geometry("300x320")
    
    frm = ctk.CTkFrame(top, fg_color=THEME["surface"], border_width=1, border_color=THEME["border"], corner_radius=12)
    frm.pack(fill="both", expand=True, padx=10, pady=10)
    
    ctk.CTkLabel(frm, text="Pilih Tanggal", font=("Arial", 14, "bold")).pack(pady=(15, 5), padx=15, anchor="w")
    
    cal = Calendar(frm, selectmode='day', date_pattern='y-mm-dd', 
                   background=THEME["surface"], foreground=THEME["text"],
                   bordercolor=THEME["border"], headersbackground=THEME["surface_light"],
                   headersforeground=THEME["text"], normalbackground=THEME["surface"],
                   normalforeground=THEME["text_secondary"], weekendbackground=THEME["surface"],
                   weekendforeground=THEME["text_secondary"], selectbackground=THEME["primary"])
    cal.pack(pady=10, padx=15, fill="both", expand=True)
    
    try: 
        cal.selection_set(datetime.strptime(source.cget("text"), "%Y-%m-%d").date())
    except: 
        pass
    
    bf = ctk.CTkFrame(frm, fg_color="transparent")
    bf.pack(pady=10, padx=15, fill="x")
    
    close = lambda: [parent.unbind_all("<Button-1>"), top.destroy()]
    
    ctk.CTkButton(bf, text="Batal", fg_color=THEME["surface_light"], hover_color=THEME["border"],
                  height=35, corner_radius=8, command=close).pack(side="left", padx=5, expand=True)
    
    ctk.CTkButton(bf, text="Oke", fg_color=THEME["primary"], hover_color=THEME["primary_dark"],
                  height=35, corner_radius=8, command=lambda: [cb_ok(cal.get_date()), close()]).pack(side="right", padx=5, expand=True)
    
    def check(e):
        if not top.winfo_exists(): return
        x, y, w, h = top.winfo_rootx(), top.winfo_rooty(), top.winfo_width(), top.winfo_height()
        sx, sy, sw, sh = source.winfo_rootx(), source.winfo_rooty(), source.winfo_width(), source.winfo_height()
        if not (x<=e.x_root<=x+w and y<=e.y_root<=y+h) and not (sx<=e.x_root<=sx+sw and sy<=e.y_root<=sy+sh): 
            close()
    
    top.after(100, lambda: parent.bind_all("<Button-1>", check, add="+"))

class EditPopup(ctk.CTkToplevel):
    def __init__(self, parent, data, cb_save, cb_del):
        super().__init__(parent)
        self.data, self.cb_save, self.cb_del = data, cb_save, cb_del
        self.title("Edit"); self.geometry("400x550")
        self.transient(parent)
        self.after(200, lambda: self.grab_set())
        
        ctk.CTkLabel(self, text="Edit Transaksi", font=("Arial", 16, "bold")).pack(pady=10)
        
        self.add_lbl("Tanggal:")
        self.btn_date = ctk.CTkButton(self, text=data.tanggal, fg_color=THEME["surface_light"],
                                     border_width=1, border_color=THEME["border"], height=35,
                                     corner_radius=8, anchor="w",
                                     command=lambda: open_manual_dropdown(self, self.btn_date, 
                                                                         lambda d: self.btn_date.configure(text=d)))
        self.btn_date.pack(pady=5, padx=20, fill="x")
        
        self.add_lbl("Tipe:")
        self.seg = ctk.CTkSegmentedButton(self, values=["PEMASUKAN", "PENGELUARAN"], 
                                         command=self.upd_cat, fg_color=THEME["surface_light"],
                                         selected_color=THEME["primary"], height=35, corner_radius=8)
        self.seg.set(data.tipe)
        self.seg.pack(pady=5, padx=20, fill="x")
        
        self.add_lbl("Kategori:")
        self.cb = ctk.CTkComboBox(self, values=[], state="normal", fg_color=THEME["surface_light"],
                                 border_color=THEME["border"], button_color=THEME["primary"],
                                 height=35, corner_radius=8)
        self.cb.pack(pady=5, padx=20, fill="x")
        self.upd_cat(data.tipe)
        self.cb.set(data.kategori)
        
        self.add_lbl("Deskripsi:")
        self.ed = ctk.CTkEntry(self, fg_color=THEME["surface_light"], border_color=THEME["border"],
                              height=35, corner_radius=8)
        self.ed.insert(0, data.deskripsi)
        self.ed.pack(pady=5, padx=20, fill="x")
        
        self.add_lbl("Nominal:")
        self.en = ctk.CTkEntry(self, fg_color=THEME["surface_light"], border_color=THEME["border"],
                              height=35, corner_radius=8)
        self.en.insert(0, str(data.nominal))
        self.en.pack(pady=5, padx=20, fill="x")
        
        ctk.CTkButton(self, text="Simpan", fg_color=THEME["primary"], hover_color=THEME["primary_dark"],
                     height=35, corner_radius=8, command=self.save).pack(pady=10, padx=20, fill="x")
        ctk.CTkButton(self, text="Hapus", fg_color=THEME["danger"], hover_color="#d43f3a",
                     height=35, corner_radius=8, command=lambda: [cb_del(data), self.destroy()]).pack(pady=5, padx=20, fill="x")

    def add_lbl(self, txt): 
        ctk.CTkLabel(self, text=txt).pack(anchor="w", padx=20)
    def upd_cat(self, v): 
        self.cb.configure(values=KAT_PEMASUKAN if v == "PEMASUKAN" else KAT_PENGELUARAN)
    def save(self):
        try: 
            self.cb_save(self.data, self.btn_date.cget("text"), self.ed.get(), int(self.en.get()), self.seg.get(), self.cb.get())
            self.destroy()
        except: 
            print("Error Input")

# frontend.py
class App(ctk.CTk):
    def __init__(self, username):  # <- tambahkan parameter username
        super().__init__()
        self.username = username   # <- simpan username aktif
        self.bk = FinanceBackend(username) # tetap seperti sebelumnya
        self.title("DompetMahasiswa")
        self.geometry("1200x750")
        self.configure(fg_color=THEME["bg"])
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.curr, self.view, self.mth = datetime.now(), "Harian", [
            "Januari", "Februari", "Maret", "April", "Mei", "Juni",
            "Juli", "Agustus", "September", "Oktober", "November", "Desember"
        ]
        self.setup_ui()

    def setup_ui(self):
        # Sidebar minimalis
        sf = ctk.CTkFrame(self, width=250, fg_color=THEME["surface"], corner_radius=0)
        sf.grid(row=0, column=0, rowspan=2, sticky="nsew")
        
        # Logo sederhana
        ctk.CTkLabel(sf, text="Dompet\nMahasiswa", font=("Arial", 20, "bold"), 
                    text_color=THEME["primary"]).pack(pady=(20, 10))
        
        # Form input minimalis
        def add_inp(txt, widget, **kw):
            ctk.CTkLabel(sf, text=txt).pack(anchor="w", padx=20, pady=(5, 0))
            w = widget(sf, **kw)
            w.pack(pady=(0, 10), padx=20, fill="x")
            return w
        
        # Tambahkan tombol Goals / Tabungan di sidebar
        from goals import GoalsBackend, GoalsGUI  # import dari file baru goals.py

        username = self.username  # <- ambil ke variabel lokal
        ctk.CTkButton(
            sf, text="Goals", fg_color="#06d6a0", hover_color="#05b889",
            height=35, corner_radius=8,
            command=lambda u=username: GoalsGUI(self, GoalsBackend(u))  # <- pakai u
        ).pack(pady=5, padx=20, fill="x")
        
        ctk.CTkButton(
            sf,
            text="🏥 Financial Health",
            fg_color="#8B5CF6",
            hover_color="#7C3AED",
            height=35,
            corner_radius=8,
            command=lambda: FinancialHealthGUI(self, self.username).show_dashboard()
        ).pack(pady=5, padx=20, fill="x")
        
        self.btn_tgl = add_inp("Tanggal:", ctk.CTkButton, 
                              text=self.curr.strftime("%Y-%m-%d"), fg_color=THEME["surface_light"],
                              border_width=1, border_color=THEME["border"], height=35, corner_radius=8,
                              anchor="w", command=lambda: open_manual_dropdown(self, self.btn_tgl, 
                                                                              lambda d: self.btn_tgl.configure(text=d)))
        
        self.seg = add_inp("Tipe:", ctk.CTkSegmentedButton, 
                          values=["PEMASUKAN", "PENGELUARAN"],
                          command=lambda v: [self.cb.configure(values=KAT_PEMASUKAN if v=="PEMASUKAN" else KAT_PENGELUARAN), 
                                           self.cb.set((KAT_PEMASUKAN if v=="PEMASUKAN" else KAT_PENGELUARAN)[0])],
                          fg_color=THEME["surface_light"], selected_color=THEME["primary"], height=35, corner_radius=8)
        self.seg.set("PENGELUARAN")
        
        self.cb = add_inp("Kategori:", ctk.CTkComboBox, 
                         values=KAT_PENGELUARAN, state="normal",
                         fg_color=THEME["surface_light"], border_color=THEME["border"],
                         button_color=THEME["primary"], height=35, corner_radius=8)
        
        self.ed = add_inp("Deskripsi:", ctk.CTkEntry, 
                         placeholder_text="Cth: Makan",
                         fg_color=THEME["surface_light"], border_color=THEME["border"], height=35, corner_radius=8)
        
        self.en = add_inp("Nominal:", ctk.CTkEntry, placeholder_text="0",
                         fg_color=THEME["surface_light"], border_color=THEME["border"], height=35, corner_radius=8)
        
        # Button sederhana
        ctk.CTkButton(sf, text="+ Tambah", command=self.add_q,
                     fg_color=THEME["surface_light"], hover_color=THEME["border"],
                     height=35, corner_radius=8).pack(pady=5, padx=20, fill="x")
        
        self.bp = ctk.CTkButton(sf, text="Proses", fg_color=THEME["primary"], 
                               hover_color=THEME["primary_dark"], height=35, corner_radius=8,
                               command=self.proc_q)
        self.bp.pack(pady=5, padx=20, fill="x")
        
        ctk.CTkButton(sf, text="Undo", fg_color=THEME["surface_light"], 
                     hover_color=THEME["danger"], height=35, corner_radius=8,
                     command=lambda: [self.bk.undo_stack(), self.ref_led()]).pack(pady=5, padx=20, fill="x")


        # Queue panel
        qf = ctk.CTkFrame(self, fg_color=THEME["surface"], corner_radius=8)
        qf.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        qf.grid_remove()  # ← INI SAJA TAMBAHANNYA

        ctk.CTkLabel(qf, text="ANTREAN", font=("Arial", 14, "bold")).pack(pady=10)
        self.sq = ctk.CTkScrollableFrame(qf, width=280, fg_color=THEME["surface_light"], corner_radius=8)
        self.sq.pack(fill="both", expand=True, padx=5, pady=5)


        # Main content area
        lf = ctk.CTkFrame(self, fg_color=THEME["surface"], corner_radius=8)
        lf.grid(row=0, column=2, padx=10, pady=10, sticky="nsew")
        
        # Stats cards minimalis - FIXED (tanpa RGBA)
        df = ctk.CTkFrame(lf, fg_color="transparent")
        df.pack(fill="x", padx=20, pady=15)
        
        self.lbs = {}
        # Saldo utama
        saldo_frame = ctk.CTkFrame(df, fg_color=THEME["primary"], corner_radius=8)
        saldo_frame.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 10))
        df.grid_columnconfigure(0, weight=1)
        
        # FIX: Ganti RGBA dengan warna solid
        ctk.CTkLabel(saldo_frame, text="SALDO", font=("Arial", 11), 
                    text_color="#E0E0E0").pack(pady=(10, 0))  # Warna abu-abu terang
        
        self.lbs["TOTAL SALDO"] = ctk.CTkLabel(saldo_frame, text="Rp 0", 
                                              font=("Arial", 22, "bold"), text_color="white")
        self.lbs["TOTAL SALDO"].pack(pady=(0, 10))
        
        # Pemasukan dan Pengeluaran dalam satu baris - LEBIH MINIMALIS
        stats_frame = ctk.CTkFrame(df, fg_color="transparent")
        stats_frame.grid(row=1, column=0, columnspan=3, sticky="ew")
        
        # Pemasukan card kecil
        inc_card = ctk.CTkFrame(stats_frame, fg_color=THEME["surface_light"], corner_radius=6, height=60)
        inc_card.pack(side="left", fill="x", expand=True, padx=(0, 5))
        inc_card.pack_propagate(False)
        
        inc_header = ctk.CTkFrame(inc_card, fg_color=THEME["income"], height=20, corner_radius=6)
        inc_header.pack(fill="x", padx=1, pady=1)
        ctk.CTkLabel(inc_header, text="PEMASUKAN", font=("Arial", 9, "bold"), 
                    text_color="white").pack(pady=1)
        
        self.lbs["PEMASUKAN"] = ctk.CTkLabel(inc_card, text="Rp 0", 
                                            font=("Arial", 14, "bold"), text_color=THEME["income"])
        self.lbs["PEMASUKAN"].pack(expand=True)
        
        # Pengeluaran card kecil
        exp_card = ctk.CTkFrame(stats_frame, fg_color=THEME["surface_light"], corner_radius=6, height=60)
        exp_card.pack(side="right", fill="x", expand=True, padx=(5, 0))
        exp_card.pack_propagate(False)
        
        exp_header = ctk.CTkFrame(exp_card, fg_color=THEME["expense"], height=20, corner_radius=6)
        exp_header.pack(fill="x", padx=1, pady=1)
        ctk.CTkLabel(exp_header, text="PENGELUARAN", font=("Arial", 9, "bold"), 
                    text_color="white").pack(pady=1)
        
        self.lbs["PENGELUARAN"] = ctk.CTkLabel(exp_card, text="Rp 0", 
                                              font=("Arial", 14, "bold"), text_color=THEME["expense"])
        self.lbs["PENGELUARAN"].pack(expand=True)

        # Filter controls
        cf = ctk.CTkFrame(lf, fg_color="transparent")
        cf.pack(fill="x", padx=15)
        
        ctk.CTkLabel(cf, text="Tampilan:").pack(side="left", padx=5)
        self.opt_view = ctk.CTkOptionMenu(cf, values=["Harian", "Mingguan", "Bulanan", "Tahunan"], 
                                         width=120, command=self.set_view)
        self.opt_view.set("Harian")
        self.opt_view.pack(side="left", padx=5)
        
        ctk.CTkLabel(cf, text="Urutkan:").pack(side="left", padx=(15, 5))
        self.opt_sort = ctk.CTkOptionMenu(cf, values=["Terbaru", "Terlama", "Pemasukan Terbesar", 
                                                    "Pemasukan Terkecil", "Pengeluaran Terbesar", "Pengeluaran Terkecil"], 
                                         width=180, command=lambda x: self.ref_led())
        self.opt_sort.set("Terbaru")
        self.opt_sort.pack(side="left", padx=5)

        # Navigation sederhana
        nf = ctk.CTkFrame(lf, fg_color=THEME["surface_light"], corner_radius=6)
        nf.pack(fill="x", padx=20, pady=10)
        nf.grid_columnconfigure(1, weight=1)
        
        ctk.CTkButton(nf, text="<", width=40, fg_color="transparent", 
                     hover_color=THEME["border"], command=lambda: self.mv_d(-1)).grid(row=0, column=0)
        self.lnav = ctk.CTkLabel(nf, text="...", font=("Arial", 14, "bold"))
        self.lnav.grid(row=0, column=1)
        ctk.CTkButton(nf, text=">", width=40, fg_color="transparent",
                     hover_color=THEME["border"], command=lambda: self.mv_d(1)).grid(row=0, column=2)

        # Transaction list
        self.sl = ctk.CTkScrollableFrame(lf, fg_color=THEME["surface_light"], corner_radius=8)
        self.sl.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.after(100, self.ref_led)

    def set_view(self, v): 
        self.view = v
        self.curr = self.curr.replace(month=1, day=1) if v=="Bulanan" else self.curr
        self.ref_led()
    
    def mv_d(self, s):
        d, v = self.curr, self.view
        if v in ["Harian", "Mingguan"]:
            self.curr = d.replace(year=d.year + (1 if s>0 else -1) if (d.month+s<1 or d.month+s>12) else d.year, 
                                 month=1 if d.month+s>12 else (12 if d.month+s<1 else d.month+s), 
                                 day=1)
        elif v == "Bulanan":
            self.curr = d.replace(year=d.year+s)
        self.ref_led()

    def add_q(self):
        try: 
            self.bk.tambah_queue(self.btn_tgl.cget("text"), self.ed.get(), int(self.en.get()), self.seg.get(), self.cb.get())
            self.ref_q()
            self.ed.delete(0, "end")
            self.en.delete(0, "end")
        except: 
            pass

    def proc_q(self):
        if not self.bk.antrean_pending: 
            return
        self.bp.configure(state="disabled", text="...")
        self.bk.proses_queue()
        self.ref_q()
        if self.bk.antrean_pending:
            self.after(50, self.proc_q)
        else:
            self.bp.configure(state="normal", text="Proses")
            self.ref_led()

    def ref_q(self):
        for w in self.sq.winfo_children(): 
            w.destroy()
        
        for i in self.bk.antrean_pending:
            c = ctk.CTkFrame(self.sq, fg_color=THEME["surface"], corner_radius=6)
            c.pack(fill="x", pady=2)
            
            # Header dengan tanggal dan badge
            header = ctk.CTkFrame(c, fg_color="transparent")
            header.pack(fill="x", padx=8, pady=(6, 0))
            
            ctk.CTkLabel(header, text=i.tanggal, font=("Arial", 9), 
                        text_color=THEME["text_secondary"]).pack(side="left")
            
            # Badge kecil untuk tipe
            badge_color = THEME["income"] if i.tipe=="PEMASUKAN" else THEME["expense"]
            badge = ctk.CTkFrame(header, fg_color=badge_color, corner_radius=3, width=40, height=18)
            badge.pack(side="right")
            badge.pack_propagate(False)
            ctk.CTkLabel(badge, text=i.tipe[:3], font=("Arial", 8, "bold"), 
                        text_color="white").pack(expand=True)
            
            # Deskripsi
            ctk.CTkLabel(c, text=i.deskripsi, font=("Arial", 11, "bold")).pack(anchor="w", padx=8, pady=(2, 0))
            
            # Footer dengan kategori dan nominal
            footer = ctk.CTkFrame(c, fg_color="transparent")
            footer.pack(fill="x", padx=8, pady=(0, 6))
            
            ctk.CTkLabel(footer, text=i.kategori, font=("Arial", 9), 
                        text_color=THEME["text_secondary"]).pack(side="left")
            
            amount_color = THEME["income"] if i.tipe=="PEMASUKAN" else THEME["expense"]
            ctk.CTkLabel(footer, text=f"{i.nominal:,}", font=("Arial", 11, "bold"),
                        text_color=amount_color).pack(side="right")

    def ref_led(self):
        self.lbs["TOTAL SALDO"].configure(text=f"Rp {self.bk.saldo:,}")
        for w in self.sl.winfo_children():
            w.destroy()
        
        data, tm, ty, sm = self.bk.get_all_data(), self.curr.month, self.curr.year, self.opt_sort.get()
        self.lnav.configure(text=f"{self.mth[tm-1]} {ty}" if self.view in ["Harian", "Mingguan"] else 
                           (f"{ty}" if self.view=="Bulanan" else "Ringkasan Tahunan"))

        if self.view == "Harian":
            fd = [x for x in data if datetime.strptime(x.tanggal, "%Y-%m-%d").month==tm and datetime.strptime(x.tanggal, "%Y-%m-%d").year==ty]
            tin = sum(x.nominal for x in fd if x.tipe=="PEMASUKAN")
            tout = sum(x.nominal for x in fd if x.tipe!="PEMASUKAN")
            
            key_map = {"Terbaru": (lambda x: x.tanggal, True), "Terlama": (lambda x: x.tanggal, False),
                       "Pemasukan Terbesar": (lambda x: (x.tipe=="PEMASUKAN", x.nominal), True), 
                       "Pemasukan Terkecil": (lambda x: (x.tipe=="PEMASUKAN", -x.nominal), True),
                       "Pengeluaran Terbesar": (lambda x: (x.tipe=="PENGELUARAN", x.nominal), True), 
                       "Pengeluaran Terkecil": (lambda x: (x.tipe=="PENGELUARAN", -x.nominal), True)}
            k, r = key_map.get(sm, (lambda x: x.tanggal, True))
            fd.sort(key=k, reverse=r)

            ld = None
            for x in fd:
                if sm in ["Terbaru", "Terlama"] and x.tanggal != ld:
                    ctk.CTkLabel(self.sl, text=f"📅 {x.tanggal}", text_color=THEME["primary"], 
                                font=("Arial", 12, "bold")).pack(fill="x", pady=(10, 2), padx=5, anchor="w")
                    ld = x.tanggal
                
                # Card transaksi minimalis
                c = ctk.CTkFrame(self.sl, fg_color=THEME["surface"], corner_radius=6)
                c.pack(fill="x", pady=2)
                
                # Warna berdasarkan tipe
                color = THEME["income"] if x.tipe=="PEMASUKAN" else THEME["expense"]
                icon = "↓" if x.tipe=="PEMASUKAN" else "↑"
                
                # Icon kecil
                ctk.CTkLabel(c, text=icon, text_color=color, font=("Arial", 14)).pack(side="left", padx=10)
                
                # Info transaksi
                info_frame = ctk.CTkFrame(c, fg_color="transparent")
                info_frame.pack(side="left", fill="both", expand=True, pady=6)
                
                ctk.CTkLabel(info_frame, text=x.deskripsi, anchor="w", font=("Arial", 12)).pack(anchor="w")
                ctk.CTkLabel(info_frame, text=x.kategori, font=("Arial", 10), 
                            text_color=THEME["text_secondary"]).pack(anchor="w", pady=(1, 0))
                
                # Action dan nominal
                action_frame = ctk.CTkFrame(c, fg_color="transparent")
                action_frame.pack(side="right", padx=10, pady=6)
                
                # Button edit kecil
                ctk.CTkButton(action_frame, text="✎", width=30, height=30, 
                            fg_color=THEME["surface_light"], hover_color=THEME["border"],
                            corner_radius=6, font=("Arial", 10),
                            command=lambda d=x: EditPopup(self, d, 
                                                         lambda d,t,de,n,tp,k: [self.bk.update_item_buku_besar(d,t,de,n,tp,k), self.ref_led()], 
                                                         lambda d: [self.bk.hapus_item_buku_besar(d), self.ref_led()])).pack(side="right", padx=(5, 0))
                
                ctk.CTkLabel(action_frame, text=f"Rp {x.nominal:,}", text_color=color,
                            font=("Arial", 12, "bold")).pack(side="right", padx=5)
        
        else:
            grp = {}
            for x in data:
                dt = datetime.strptime(x.tanggal, "%Y-%m-%d")
                k, l = None, ""
                
                if self.view=="Mingguan" and dt.month==tm and dt.year==ty:
                    k = (dt.day-1)//7+1
                    l = f"Minggu {k}"
                elif self.view=="Bulanan" and dt.year==ty:
                    k = dt.month
                    l = self.mth[k-1]
                elif self.view=="Tahunan":
                    k = dt.year
                    l = str(k)
                
                if k:
                    if k not in grp:
                        grp[k] = {'in':0, 'out':0, 'l':l}
                    grp[k]['in' if x.tipe=="PEMASUKAN" else 'out'] += x.nominal
            
            res = [{'k':k, **v} for k,v in grp.items()]
            tin = sum(x['in'] for x in res)
            tout = sum(x['out'] for x in res)
            
            if "Pemasukan" in sm:
                res.sort(key=lambda x: x['in'], reverse="Terbesar" in sm)
            elif "Pengeluaran" in sm:
                res.sort(key=lambda x: x['out'], reverse="Terbesar" in sm)
            else:
                res.sort(key=lambda x: x['k'], reverse=sm=="Terbaru")
            
            for x in res:
                c = ctk.CTkFrame(self.sl, fg_color=THEME["surface"], corner_radius=6)
                c.pack(fill="x", pady=2)
                
                # Header periode
                ctk.CTkLabel(c, text=x['l'], font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=(8, 4))
                
                # Stats dalam satu baris
                stats_frame = ctk.CTkFrame(c, fg_color="transparent")
                stats_frame.pack(fill="x", padx=10, pady=(0, 8))
                
                if x['in']:
                    ctk.CTkLabel(stats_frame, text=f"Pemasukan: {x['in']:,}", 
                                text_color=THEME["income"], font=("Arial", 10)).pack(side="left", padx=(0, 15))
                
                if x['out']:
                    ctk.CTkLabel(stats_frame, text=f"Pengeluaran: {x['out']:,}", 
                                text_color=THEME["expense"], font=("Arial", 10)).pack(side="left", padx=(0, 15))
                
                net = x['in'] - x['out']
                net_color = THEME["income"] if net >= 0 else THEME["expense"]
                ctk.CTkLabel(stats_frame, text=f"Net: {net:,}", 
                            text_color=net_color, font=("Arial", 11, "bold")).pack(side="right")

        # Update pemasukan dan pengeluaran
        self.lbs["PEMASUKAN"].configure(text=f"Rp {tin:,}")
        self.lbs["PENGELUARAN"].configure(text=f"Rp {tout:,}")

if __name__ == "__main__": 
    App().mainloop()