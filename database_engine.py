import sqlite3
import logging
from typing import List, Optional
from dataclasses import dataclass

# Profesyonel Log Sistemi
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("MunicipalDB")

@dataclass
class Citizen:
    id: Optional[int]
    full_name: str
    tc_no: str
    service_type: str
    status: str = "Pending"

class CitizenRepository:
    """Data Access Object (DAO) Katmanı: Veritabanı işlemlerini kapsüller."""
    def __init__(self, db_path: str = "municipal_enterprise.db"):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._get_connection() as conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS citizens (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                full_name TEXT NOT NULL,
                                tc_no TEXT UNIQUE NOT NULL,
                                service_type TEXT,
                                status TEXT
                            )''')
            conn.commit()

    def save(self, citizen: Citizen) -> bool:
        """Yeni bir vatandaş kaydı oluşturur."""
        try:
            with self._get_connection() as conn:
                conn.execute("INSERT INTO citizens (full_name, tc_no, service_type, status) VALUES (?, ?, ?, ?)",
                             (citizen.full_name, citizen.tc_no, citizen.service_type, citizen.status))
                conn.commit()
                logger.info(f"Kayıt Başarılı: {citizen.full_name}")
                return True
        except sqlite3.IntegrityError:
            logger.error(f"Hata: {citizen.tc_no} numaralı TC zaten kayıtlı.")
            return False

    def find_all(self) -> List[Citizen]:
        """Tüm kayıtları Citizen nesnesi listesi olarak döner."""
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT * FROM citizens")
            return [Citizen(*row) for row in cursor.fetchall()]

class MunicipalService:
    """Business Logic (İş Mantığı) Katmanı."""
    def __init__(self, repo: CitizenRepository):
        self.repo = repo

    def process_application(self, name: str, tc: str, service: str):
        if len(tc) != 11:
            raise ValueError("TC Kimlik Numarası 11 haneli olmalıdır.")
        
        citizen = Citizen(None, name, tc, service)
        return self.repo.save(citizen)

if __name__ == "__main__":
    service = MunicipalService(CitizenRepository())
    try:
        service.process_application("Sidal Sınırtaş", "12345678901", "AI Consultancy")
        print("Sistem Aktif: Kayıtlar başarıyla işlendi.")
    except Exception as e:
        print(f"Sistem Hatası: {e}")
