from typing import Any, Dict, List, Tuple

import psycopg2


class DBManager:
    """Класс для работы с базой данных PostgreSQL"""

    def __init__(self, db_config: Dict[str, Any]):
        self.db_config = db_config
        self.conn = None
        self.cursor = None
        self._connect()

    def _connect(self):
        try:
            self.conn = psycopg2.connect(**self.db_config)
            self.cursor = self.conn.cursor()
            print("Подключение к базе данных установлено")
        except Exception as e:
            print(f"Произошла ошибка при подключении к базе данных: {e}")
            raise

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
            print("Соединение с базой данных закрыто")

    def commit(self):
        if self.conn:
            self.conn.commit()

    def rollback(self):
        if self.conn:
            self.conn.rollback()

    def create_tables(self, sql_file_path: str):
        """Создаёт таблицы, выполняя SQL из файла."""
        with open(sql_file_path, "r", encoding="utf-8") as f:
            sql_script = f.read()
            for cmd in sql_script.split(";"):
                cmd = cmd.strip()
                if cmd:
                    self.cursor.execute(cmd)
        self.commit()

    def insert_countries(self, countries_data: List[Dict]):
        """Вставляет данные о странах в таблицу countries."""
        for c in countries_data:
            self.cursor.execute(
                """
                INSERT INTO coursework.countries
                (country_name, country_code, min_latitude, max_latitude, min_longitude, max_longitude)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (country_name) DO UPDATE SET
                    min_latitude = EXCLUDED.min_latitude,
                    max_latitude = EXCLUDED.max_latitude,
                    min_longitude = EXCLUDED.min_longitude,
                    max_longitude = EXCLUDED.max_longitude
                """,
                (
                    c["country_name"],
                    c.get("country_code"),
                    c["min_latitude"],
                    c["max_latitude"],
                    c["min_longitude"],
                    c["max_longitude"],
                ),
            )
        self.commit()

    def insert_aeroplanes(self, aircraft_data: List[Dict]):
        """Вставляет данные о самолётах в таблицу aeroplanes."""
        for a in aircraft_data:
            self.cursor.execute(
                """
                INSERT INTO coursework.aeroplanes
                (icao24, callsign, country_name, origin_country, velocity, heading, longitude, latitude, altitude, last_seen)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    a.get("icao24"),
                    a.get("callsign"),
                    a.get("country_name"),
                    a.get("origin_country"),
                    a.get("velocity"),
                    a.get("heading"),
                    a.get("longitude"),
                    a.get("latitude"),
                    a.get("altitude"),
                    a.get("last_seen"),
                ),
            )
        self.commit()

    def get_statistics(self) -> Dict:
        """Возвращает общую статистику по данным в базе."""
        self.cursor.execute("SELECT COUNT(*) FROM coursework.aeroplanes")
        total_planes = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(DISTINCT icao24) FROM coursework.aeroplanes")
        unique_planes = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM coursework.countries")
        total_countries = self.cursor.fetchone()[0]

        return {
            'total_aircraft_records': total_planes,
            'unique_aircraft': unique_planes,
            'monitored_countries': total_countries
        }

    def get_countries_and_aeroplanes_count(self) -> List[Tuple]:
        """Возвращает список стран и количество самолётов над ними."""
        self.cursor.execute("""
            SELECT c.country_name, COUNT(a.aeroplane_id)
            FROM coursework.countries c
            LEFT JOIN coursework.aeroplanes a ON c.country_name = a.country_name
            GROUP BY c.country_name ORDER BY COUNT DESC
        """)
        return self.cursor.fetchall()

    def get_all_aeroplanes(self) -> List[Tuple]:
        """Возвращает список всех воздушных судов."""
        self.cursor.execute(
            "SELECT * FROM coursework.aeroplanes ORDER BY last_seen DESC"
        )
        return self.cursor.fetchall()

    def get_avg_speed(self) -> float:
        """Возвращает среднюю скорость самолётов (м/с)."""
        self.cursor.execute(
            "SELECT AVG(velocity) FROM coursework.aeroplanes WHERE velocity > 0"
        )
        result = self.cursor.fetchone()
        return result[0] if result and result[0] else 0.0

    def get_aeroplanes_with_higher_speed(self) -> List[Tuple]:
        """Возвращает самолёты со скоростью выше средней."""
        avg = self.get_avg_speed()
        self.cursor.execute(
            """
            SELECT icao24, callsign, velocity, country_name
            FROM coursework.aeroplanes WHERE velocity > %s ORDER BY velocity DESC
            """,
            (avg,),
        )
        return self.cursor.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str) -> List[Tuple]:
        """Возвращает самолёты, в позывном которых есть keyword."""
        self.cursor.execute(
            """
            SELECT icao24, callsign, velocity, country_name
            FROM coursework.aeroplanes WHERE callsign ILIKE %s
            """,
            (f"%{keyword}%",),
        )
        return self.cursor.fetchall()
