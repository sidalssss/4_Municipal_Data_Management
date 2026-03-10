import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
import datetime

class DatabaseManager:
    """Veritabanı CRUD işlemlerini yöneten profesyonel sınıf."""
    def __init__(self, db_name="municipality_records.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self._create_table()

    def _create_table(self):
        query = '''CREATE TABLE IF NOT EXISTS citizens (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    tc_no TEXT UNIQUE,
                    service_type TEXT,
                    application_date TEXT,
                    status TEXT DEFAULT 'Beklemede'
                   )'''
        self.cursor.execute(query)
        self.conn.commit()

    def add_record(self, name, tc, service):
        try:
            date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            self.cursor.execute("INSERT INTO citizens (full_name, tc_no, service_type, application_date) VALUES (?, ?, ?, ?)", 
                               (name, tc, service, date))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def fetch_all(self):
        self.cursor.execute("SELECT * FROM citizens ORDER BY id DESC")
        return self.cursor.fetchall()

    def delete_record(self, record_id):
        self.cursor.execute("DELETE FROM citizens WHERE id=?", (record_id,))
        self.conn.commit()

class MunicipalApp:
    """Kullanıcı Arayüzü (GUI) Modülü."""
    def __init__(self, root):
        self.db = DatabaseManager()
        self.root = root
        self.root.title("Sidal Sınırtaş - Belediye Veri Yönetim Sistemi v3.0")
        self.root.geometry("800x600")
        self.root.configure(bg="#f0f0f0")
        
        self._setup_ui()
        self._refresh_table()

    def _setup_ui(self):
        # Üst Panel (Form)
        header = tk.Frame(self.root, bg="#2c3e50", height=60)
        header.pack(fill='x')
        tk.Label(header, text="Vatandaş Başvuru Yönetimi", fg="white", bg="#2c3e50", font=("Arial", 16, "bold")).pack(pady=15)

        form_frame = tk.LabelFrame(self.root, text="Yeni Kayıt Ekle", padx=20, pady=20)
        form_frame.pack(fill='x', padx=20, pady=10)

        # Girdiler
        tk.Label(form_frame, text="Ad Soyad:").grid(row=0, column=0, sticky='w')
        self.ent_name = tk.Entry(form_frame, width=30)
        self.ent_name.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(form_frame, text="TC Kimlik:").grid(row=0, column=2, sticky='w')
        self.ent_tc = tk.Entry(form_frame, width=30)
        self.ent_tc.grid(row=0, column=3, padx=10, pady=5)

        tk.Label(form_frame, text="Hizmet Türü:").grid(row=1, column=0, sticky='w')
        self.combo_service = ttk.Combobox(form_frame, values=["Sosyal Yardım", "İmar", "Ulaşım", "Altyapı", "Diğer"], width=27)
        self.combo_service.grid(row=1, column=1, padx=10, pady=5)

        tk.Button(form_frame, text="Sisteme Kaydet", bg="#27ae60", fg="white", font=("Arial", 10, "bold"), 
                  command=self.save_data, width=20).grid(row=1, column=3, pady=10)

        # Alt Panel (Tablo)
        self.tree = ttk.Treeview(self.root, columns=("ID", "Ad Soyad", "TC No", "Hizmet", "Tarih", "Durum"), show='headings')
        for col in ("ID", "Ad Soyad", "TC No", "Hizmet", "Tarih", "Durum"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        self.tree.pack(fill='both', expand=True, padx=20, pady=10)

    def save_data(self):
        name = self.ent_name.get()
        tc = self.ent_tc.get()
        service = self.combo_service.get()
        
        if name and tc and service:
            if self.db.add_record(name, tc, service):
                messagebox.showinfo("Başarılı", "Kayıt veritabanına eklendi.")
                self._clear_form()
                self._refresh_table()
            else:
                messagebox.showerror("Hata", "Bu TC No ile zaten bir kayıt mevcut.")
        else:
            messagebox.showwarning("Eksik Bilgi", "Lütfen tüm alanları doldurun.")

    def _refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in self.db.fetch_all():
            self.tree.insert("", "end", values=row)

    def _clear_form(self):
        self.ent_name.delete(0, 'end')
        self.ent_tc.delete(0, 'end')
        self.combo_service.set('')

if __name__ == "__main__":
    root = tk.Tk()
    app = MunicipalApp(root)
    root.mainloop()
