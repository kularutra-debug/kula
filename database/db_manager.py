import sqlite3
from typing import List, Dict, Any

class DBManager:
    def __init__(self, db_path: str = "is_asset_management.db"):
        self.db_path = db_path
        self.init_database()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_database(self):
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS departments (id INTEGER PRIMARY KEY AUTOINCREMENT, dept_name TEXT UNIQUE, room_number TEXT);")
            cur.execute("CREATE TABLE IF NOT EXISTS categories (id INTEGER PRIMARY KEY AUTOINCREMENT, category_name TEXT UNIQUE);")
            cur.execute("CREATE TABLE IF NOT EXISTS assets (id INTEGER PRIMARY KEY AUTOINCREMENT, inventory_code TEXT UNIQUE, title TEXT, dept_id INTEGER REFERENCES departments(id), category_id INTEGER REFERENCES categories(id), price REAL, status TEXT);")

            cur.execute("SELECT COUNT(*) FROM departments;")
            if cur.fetchone()[0] == 0:
                cur.executemany("INSERT INTO departments (dept_name, room_number) VALUES (?, ?);", [
                    ("ИТ-отдел и серверная", "Ауд. 204"),
                    ("Бухгалтерия", "Ауд. 105"),
                    ("Учебная лаборатория", "Ауд. 312")
                ])
                cur.executemany("INSERT INTO categories (category_name) VALUES (?);", [
                    ("Компьютеры и ноутбуки",),
                    ("Сетевое оборудование",),
                    ("Периферия и оргтехника",)
                ])
                cur.executemany("INSERT INTO assets (inventory_code, title, dept_id, category_id, price, status) VALUES (?, ?, ?, ?, ?, ?);", [
                    ("INV-2026-001", "Сервер HP ProLiant DL380", 1, 2, 350000.0, "В эксплуатации"),
                    ("INV-2026-002", "Рабочая станция i5/16GB", 2, 1, 65000.0, "В эксплуатации"),
                    ("INV-2026-003", "МФУ лазерное Kyocera", 2, 3, 42000.0, "На складе"),
                    ("INV-2026-004", "Коммутатор Cisco Catalyst", 1, 2, 120000.0, "В эксплуатации"),
                    ("INV-2026-005", "Монитор 27 IPS 144Hz", 3, 1, 24000.0, "В эксплуатации")
                ])
                conn.commit()

    def fetch_all_assets(self) -> List[Dict[str, Any]]:
        query = """
        SELECT a.id, a.inventory_code, a.title, d.dept_name, c.category_name, a.price, a.status
        FROM assets a
        JOIN departments d ON a.dept_id = d.id
        JOIN categories c ON a.category_id = c.id
        ORDER BY a.id ASC;
        """
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute(query)
            return [dict(row) for row in cur.fetchall()]