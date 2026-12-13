import random
import mysql.connector
from faker import Faker

config = {
    'user': 'root',
    'password': '',
    'host': '127.0.0.1',
    'database': 'avtosalon',
}

fake = Faker('ru_RU')

NUM_CARS = 200
NUM_CLIENTS = 1000
NUM_TEST_DRIVES = 1500

CARS = {
    "Toyota": ["Camry", "Corolla", "RAV4", "Land Cruiser", "Highlander"],
    "Volkswagen": ["Polo", "Tiguan", "Passat", "Golf", "Touareg"],
    "BMW": ["3 Series", "5 Series", "X3", "X5", "X6"],
    "Mercedes-Benz": ["C-Class", "E-Class", "GLC", "GLE", "A-Class"],
    "Audi": ["A4", "A6", "Q3", "Q5", "Q7"],
    "Kia": ["Rio", "Sportage", "Sorento", "Ceed", "K5"],
    "Hyundai": ["Solaris", "Creta", "Tucson", "Santa Fe", "Elantra"],
    "Skoda": ["Octavia", "Rapid", "Kodiaq", "Karoq", "Superb"],
    "Lada": ["Granta", "Vesta", "Niva Travel", "Largus", "XRAY"],
    "Mazda": ["3", "6", "CX-5", "CX-9", "MX-5"],
}

OPTIONS = [
    ("Кожаный салон", 85000), ("Панорамная крыша", 70000), ("Подогрев сидений", 15000),
    ("Подогрев руля", 8000), ("Камера заднего вида", 20000), ("Круиз-контроль", 25000),
    ("Адаптивный круиз-контроль", 60000), ("Парктроники", 18000), ("Навигационная система", 35000),
    ("Мультимедиа с большим экраном", 45000), ("Беспроводная зарядка телефона", 9000),
    ("Светодиодные фары", 40000), ("Легкосплавные диски R19", 55000), ("Электропривод багажника", 30000),
    ("Климат-контроль двухзонный", 28000), ("Система кругового обзора", 65000),
    ("Акустика Premium", 50000), ("Бесключевой доступ", 22000), ("Датчик дождя и света", 7000),
    ("Автопарковка", 75000),
]

try:
    connection = mysql.connector.connect(**config)
    cursor = connection.cursor()
    print("Успешное подключение к базе данных.")

    print("Очистка старых данных...")
    cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
    for table in ("тест-драйв", "комплектация", "характеристики",
                  "автомобили", "клиенты", "доп. опции"):
        cursor.execute(f"TRUNCATE TABLE `{table}`;")
    cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")

    print("Добавление дополнительных опций...")
    cursor.executemany(
        "INSERT INTO `доп. опции` (`Название_опции`, `Стоимость`) VALUES (%s, %s)",
        [(name, price) for name, price in OPTIONS],
    )
    cursor.execute("SELECT `ID_Опции` FROM `доп. опции`")
    option_ids = [row[0] for row in cursor.fetchall()]

    print(f"Генерация {NUM_CLIENTS} клиентов...")
    clients_data = [(fake.name(), fake.phone_number()[:20]) for _ in range(NUM_CLIENTS)]
    cursor.executemany(
        "INSERT INTO `клиенты` (`ФИО`, `Телефон`) VALUES (%s, %s)",
        clients_data,
    )
    cursor.execute("SELECT `ID_Клиента` FROM `клиенты`")
    client_ids = [row[0] for row in cursor.fetchall()]

    print(f"Генерация {NUM_CARS} автомобилей...")
    cars_data = []
    for _ in range(NUM_CARS):
        brand = random.choice(list(CARS))
        model = random.choice(CARS[brand])
        price = round(random.uniform(800_000, 9_000_000), 2)
        cars_data.append((brand, model, price))
    cursor.executemany(
        "INSERT INTO `автомобили` (`Марка`, `Модель`, `Цена`) VALUES (%s, %s, %s)",
        cars_data,
    )
    cursor.execute("SELECT `ID_Автомобиля` FROM `автомобили`")
    car_ids = [row[0] for row in cursor.fetchall()]

    print("Генерация характеристик...")
    specs_data = []
    for car_id in car_ids:
        vin = fake.unique.vin()
        volume = round(random.uniform(1.0, 5.0), 1)
        power = random.randint(70, 600)
        specs_data.append((car_id, vin, volume, power))
    cursor.executemany(
        "INSERT INTO `характеристики` (`ID_Автомобиля`, `VIN`, `Объем_двигателя`, `Мощность`) "
        "VALUES (%s, %s, %s, %s)",
        specs_data,
    )

    print("Заполнение комплектаций...")
    equipment_data = []
    for car_id in car_ids:
        for option_id in random.sample(option_ids, random.randint(2, 6)):
            equipment_data.append((car_id, option_id))
    cursor.executemany(
        "INSERT INTO `комплектация` (`ID_Автомобиля`, `ID_Опции`) VALUES (%s, %s)",
        equipment_data,
    )

    print(f"Генерация {NUM_TEST_DRIVES} тест-драйвов...")
    drives_data = []
    for _ in range(NUM_TEST_DRIVES):
        drives_data.append((
            random.choice(client_ids),
            random.choice(car_ids),
            fake.date_time_between(start_date='-1y', end_date='now'),
        ))
    cursor.executemany(
        "INSERT INTO `тест-драйв` (`ID_Клиента`, `ID_Автомобиля`, `Дата_Время`) VALUES (%s, %s, %s)",
        drives_data,
    )

    connection.commit()
    print("\n[УСПЕХ] База данных заполнена связными синтетическими данными!")
    print(f"Добавлено: {len(OPTIONS)} опций, {NUM_CLIENTS} клиентов, {NUM_CARS} автомобилей "
          f"(и характеристик), {len(equipment_data)} записей комплектации, "
          f"{NUM_TEST_DRIVES} тест-драйвов.")

except mysql.connector.Error as err:
    print(f"\n[ОШИБКА] Произошел сбой при работе с MySQL: {err}")
    if 'connection' in locals():
        connection.rollback()
finally:
    if 'connection' in locals() and connection.is_connected():
        cursor.close()
        connection.close()
        print("Соединение с БД закрыто.")
