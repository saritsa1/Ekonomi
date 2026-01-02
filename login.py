import customtkinter as ctk
import sqlite3, os, hashlib
from frontend import App

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USER_DB = os.path.join(BASE_DIR, "users.db")

DEFAULT_USER = "wira"
DEFAULT_PASS = "wiradharma"

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


def hash_pwd(pwd):
    return hashlib.sha256(pwd.encode()).hexdigest()


def init_user_db():
    with sqlite3.connect(USER_DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password TEXT
            )
        """)

        # Pastikan akun lama (wira) tetap ada
        cek = conn.execute(
            "SELECT username FROM users WHERE username=?",
            (DEFAULT_USER,)
        ).fetchone()

        if not cek:
            conn.execute(
                "INSERT INTO users VALUES (?, ?)",
                (DEFAULT_USER, hash_pwd(DEFAULT_PASS))
            )
            conn.commit()


class LoginApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Login - DompetMahasiswa")
        self.geometry("420x420")
        self.resizable(False, False)

        init_user_db()
        self.build_ui()
        self.bind("<Return>", lambda e: self.login())

    def build_ui(self):
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(expand=True, fill="both", padx=20, pady=20)

        ctk.CTkLabel(
            frame,
            text="DompetMahasiswa",
            font=("Arial", 20, "bold")
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            frame,
            text="Login / Daftar Akun",
            font=("Arial", 12)
        ).pack(pady=(0, 20))

        self.username = ctk.CTkEntry(frame, placeholder_text="Username")
        self.username.pack(pady=8, padx=40, fill="x")

        self.password = ctk.CTkEntry(frame, placeholder_text="Password", show="*")
        self.password.pack(pady=8, padx=40, fill="x")

        self.info = ctk.CTkLabel(frame, text="", text_color="red")
        self.info.pack(pady=5)

        ctk.CTkButton(
            frame,
            text="Login",
            command=self.login
        ).pack(pady=(10, 5), padx=40, fill="x")

        ctk.CTkButton(
            frame,
            text="Daftar Akun Baru",
            fg_color="#475569",
            hover_color="#64748b",
            command=self.register
        ).pack(pady=5, padx=40, fill="x")

    def login(self):
        u = self.username.get().strip()
        p = self.password.get().strip()

        if not u or not p:
            self.info.configure(text="Lengkapi username dan password")
            return

        with sqlite3.connect(USER_DB) as conn:
            row = conn.execute(
                "SELECT password FROM users WHERE username=?",
                (u,)
            ).fetchone()

        if not row or row[0] != hash_pwd(p):
            self.info.configure(text="Username atau password salah")
            return

        self.open_app(u)

    def register(self):
        u = self.username.get().strip()
        p = self.password.get().strip()

        if not u or not p:
            self.info.configure(text="Username dan password wajib diisi")
            return

        with sqlite3.connect(USER_DB) as conn:
            try:
                conn.execute(
                    "INSERT INTO users VALUES (?, ?)",
                    (u, hash_pwd(p))
                )
                conn.commit()
            except:
                self.info.configure(text="Username sudah terdaftar")
                return

        # Database akun baru (kosong)
        db_user = os.path.join(BASE_DIR, f"database_keuangan_{u}.db")
        if not os.path.exists(db_user):
            with sqlite3.connect(db_user) as conn:
                conn.execute("""
                    CREATE TABLE transaksi (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        tanggal TEXT,
                        deskripsi TEXT,
                        nominal INTEGER,
                        tipe TEXT,
                        kategori TEXT,
                        waktu TEXT
                    )
                """)

        self.info.configure(
            text="Akun berhasil dibuat",
            text_color="green"
        )

    def open_app(self, username):
        db_path = os.path.join(
            BASE_DIR,
            f"database_keuangan_{username}.db"
        )

        os.environ["ACTIVE_DB"] = db_path

        self.withdraw()
        app = App(username)
        app.protocol("WM_DELETE_WINDOW", self.destroy)
        app.mainloop()


if __name__ == "__main__":
    LoginApp().mainloop()
