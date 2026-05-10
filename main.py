import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.config import COUNTRIES, DB_CONFIG
from src.db_manager import DBManager
from src.nominatim_client import NominatimClient
from src.opensky_client import OpenSkyClient

print("Текущая директория:", os.getcwd())
print("Путь к main.py:", os.path.dirname(__file__))
print("Полный путь к SQL:", os.path.join(os.path.dirname(__file__), "..", "sql", "create_tables.sql"))


def main():
    print("=" * 60)
    print("✈️  СИСТЕМА МОНИТОРИНГА ВОЗДУШНОГО ПРОСТРАНСТВА")
    print("=" * 60)

    nominatim = NominatimClient()
    opensky = OpenSkyClient()
    db = DBManager(DB_CONFIG)

    # sql_path = os.path.join(os.path.dirname(__file__), "..", "sql", "create_tables.sql")
    # db.create_tables(sql_path)

    print("\n🌍 Получение координат стран...")
    countries_data = nominatim.get_countries_data(COUNTRIES)

    if not countries_data:
        print("❌ Не удалось получить данные о странах")
        db.close()
        return

    for c in countries_data:
        print(f"   📍 {c['country_name']}: ({c['min_latitude']}, {c['min_longitude']}) → "
              f"({c['max_latitude']}, {c['max_longitude']})")

    db.insert_countries(countries_data)

    print("\n✈️ Получение данных о самолётах...")
    all_aircraft = []

    for country in countries_data:
        print(f"   Обработка: {country['country_name']}")
        bbox = (country['min_latitude'], country['max_latitude'],
                country['min_longitude'], country['max_longitude'])

        states = opensky.get_data(bbox)
        aircraft = opensky.parse_aircraft_data(states, country['country_name'])
        print(f"      Найдено самолётов: {len(aircraft)}")
        all_aircraft.extend(aircraft)

    print(f"\n💾 Сохранение {len(all_aircraft)} самолётов...")
    db.insert_aeroplanes(all_aircraft)

    print("\n📊 АНАЛИЗ ДАННЫХ")
    print("-" * 40)

    stats = db.get_statistics()
    print(f"📈 Статистика: {stats['total_aircraft_records']} записей, "
          f"{stats['unique_aircraft']} уникальных, {stats['monitored_countries']} стран")

    print("\n🌍 Самолёты по странам:")
    for country, count in db.get_countries_and_aeroplanes_count():
        print(f"   - {country}: {count}")

    avg_speed = db.get_avg_speed()
    avg_speed_float = float(avg_speed)
    print(f"\n📊 Средняя скорость: {avg_speed_float:.2f} м/с ({avg_speed_float * 3.6:.2f} км/ч)")

    fast = db.get_aeroplanes_with_higher_speed()
    print(f"\n🚀 Самолёты быстрее среднего: {len(fast)}")
    for plane in fast[:5]:
        print(f"   - {plane[1]}: {plane[2]:.2f} м/с")

    keyword = "UAL"
    found = db.get_aeroplanes_with_keyword(keyword)
    print(f"\n🔍 Самолёты с '{keyword}' в позывном: {len(found)}")

    db.close()
    print("\n✅ Программа завершена")


if __name__ == "__main__":
    main()
