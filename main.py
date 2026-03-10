import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

class MunicipalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sidal Sınırtaş - Belediye Veri Yönetim Sistemi")
        self.root.geometry("600x400")
        
        # Veritabanı bağlantısı
        self.conn = sqlite3.connect('municipality_data.db')
        self.create_table()
        
        # UI Elemanları
        tk.Label(root, text="Ad Soyad:").grid(row=0, column=0, padx=10, pady=10)
        self.ent_name = tk.Entry(root)
        self.ent_name.grid(row=0, column=1)
        
        tk.Label(root, text="Hizmet Türü:").grid(row=1, column=0, padx=10, pady=10)
        self.ent_service = tk.Entry(root)
        self.ent_service.grid(row=1, column=1)
        
        tk.Button(root, text="Kaydet", command=self.save_data).grid(row=2, column=0, columnspan=2, pady=10)
        
        # Tablo
        self.tree = ttk.Treeview(root, columns=("ID", "Name", "Service"), show='headings')
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Ad Soyad")
        self.tree.heading("Service", text="Hizmet")
        self.tree.grid(row=3, column=0, columnspan=2, padx=10, pady=10)
        
        self.load_data()

    def create_table(self):
        cursor = self.conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS records (id INTEGER PRIMARY KEY, name TEXT, service TEXT)''')
        self.conn.commit()

    def save_data(self):
        name = self.ent_name.get()
        service = self.ent_service.get()
        if name and service:
            cursor = self.conn.cursor()
            cursor.execute("INSERT INTO records (name, service) VALUES (?, ?)", (name, service))
            self.conn.commit()
            messagebox.showinfo("Başarılı", "Veri kaydedildi.")
            self.load_data()
        else:
            messagebox.showwarning("Hata", "Tüm alanları doldurun.")

    def load_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM records")
        for row in cursor.fetchall():
            self.tree.insert("", tk.END, values=row)

if __name__ == "__main__":
    root = tk.Tk()
    app = MunicipalApp(root)
    root.mainloop()
