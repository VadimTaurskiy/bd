import mysql.connector
from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(
    title="Автосалон CRUD API",
    description="REST API для управления базой данных автосалона",
    version="1.0.0"
)

DB_CONFIG = {
    'user': 'root',
    'password': '',
    'host': '127.0.0.1',
    'database': 'avtosalon',
}


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


class OptionBase(BaseModel):
    name: str = Field(..., max_length=150, example="Кожаный салон")
    price: Decimal = Field(..., ge=0, example=85000)


class OptionResponse(OptionBase):
    option_id: int


class ClientBase(BaseModel):
    full_name: str = Field(..., max_length=150, example="Иванов Иван Иванович")
    phone: str = Field(..., max_length=20, example="+7 912 345-67-89")


class ClientResponse(ClientBase):
    client_id: int


class CarBase(BaseModel):
    brand: str = Field(..., max_length=100, example="Toyota")
    model: str = Field(..., max_length=100, example="Camry")
    price: Decimal = Field(..., gt=0, example=2500000)


class CarResponse(CarBase):
    car_id: int


class SpecBase(BaseModel):
    vin: str = Field(..., min_length=17, max_length=17, example="XTA210930Y2765432")
    engine_volume: Decimal = Field(..., gt=0, example=2.0)
    power: int = Field(..., gt=0, example=150)


class SpecCreate(SpecBase):
    car_id: int = Field(..., example=1)


class TestDriveBase(BaseModel):
    client_id: int = Field(..., example=1)
    car_id: int = Field(..., example=1)
    date_time: datetime = Field(..., example="2026-11-20T15:30:00")


class TestDriveResponse(TestDriveBase):
    test_drive_id: int


class EquipmentBase(BaseModel):
    car_id: int = Field(..., example=1)
    option_id: int = Field(..., example=1)


@app.post("/options/", response_model=OptionResponse, status_code=status.HTTP_201_CREATED, tags=["Доп. опции"])
def create_option(item: OptionBase):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        query = "INSERT INTO `доп. опции` (`Название_опции`, `Стоимость`) VALUES (%s, %s)"
        values = (item.name, item.price,)
        cursor.execute(query, values)
        conn.commit()
        return {**item.model_dump(), "option_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/options/", response_model=List[OptionResponse], tags=["Доп. опции"])
def read_options(limit: int = 100, offset: int = 0):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT `ID_Опции` AS option_id, `Название_опции` AS name, `Стоимость` AS price FROM `доп. опции` LIMIT %s OFFSET %s"
        cursor.execute(query, (limit, offset))
        return cursor.fetchall()
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/options/{option_id}", response_model=OptionResponse, tags=["Доп. опции"])
def read_option(option_id: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT `ID_Опции` AS option_id, `Название_опции` AS name, `Стоимость` AS price FROM `доп. опции` WHERE `ID_Опции` = %s"
        cursor.execute(query, (option_id,))
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=404, detail="Запись не найдена")
        return result
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.put("/options/{option_id}", response_model=OptionResponse, tags=["Доп. опции"])
def update_option(option_id: int, item: OptionBase):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT `ID_Опции` FROM `доп. опции` WHERE `ID_Опции` = %s", (option_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Запись не найдена")

        query = "UPDATE `доп. опции` SET `Название_опции` = %s, `Стоимость` = %s WHERE `ID_Опции` = %s"
        values = (item.name, item.price, option_id)
        cursor.execute(query, values)
        conn.commit()
        return {**item.model_dump(), "option_id": option_id}
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.delete("/options/{option_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Доп. опции"])
def delete_option(option_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT `ID_Опции` FROM `доп. опции` WHERE `ID_Опции` = %s", (option_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Запись не найдена")

        cursor.execute("DELETE FROM `доп. опции` WHERE `ID_Опции` = %s", (option_id,))
        conn.commit()
        return None
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.post("/clients/", response_model=ClientResponse, status_code=status.HTTP_201_CREATED, tags=["Клиенты"])
def create_client(item: ClientBase):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        query = "INSERT INTO `клиенты` (`ФИО`, `Телефон`) VALUES (%s, %s)"
        values = (item.full_name, item.phone,)
        cursor.execute(query, values)
        conn.commit()
        return {**item.model_dump(), "client_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/clients/", response_model=List[ClientResponse], tags=["Клиенты"])
def read_clients(limit: int = 100, offset: int = 0):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT `ID_Клиента` AS client_id, `ФИО` AS full_name, `Телефон` AS phone FROM `клиенты` LIMIT %s OFFSET %s"
        cursor.execute(query, (limit, offset))
        return cursor.fetchall()
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/clients/{client_id}", response_model=ClientResponse, tags=["Клиенты"])
def read_client(client_id: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT `ID_Клиента` AS client_id, `ФИО` AS full_name, `Телефон` AS phone FROM `клиенты` WHERE `ID_Клиента` = %s"
        cursor.execute(query, (client_id,))
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=404, detail="Запись не найдена")
        return result
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.put("/clients/{client_id}", response_model=ClientResponse, tags=["Клиенты"])
def update_client(client_id: int, item: ClientBase):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT `ID_Клиента` FROM `клиенты` WHERE `ID_Клиента` = %s", (client_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Запись не найдена")

        query = "UPDATE `клиенты` SET `ФИО` = %s, `Телефон` = %s WHERE `ID_Клиента` = %s"
        values = (item.full_name, item.phone, client_id)
        cursor.execute(query, values)
        conn.commit()
        return {**item.model_dump(), "client_id": client_id}
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.delete("/clients/{client_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Клиенты"])
def delete_client(client_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT `ID_Клиента` FROM `клиенты` WHERE `ID_Клиента` = %s", (client_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Запись не найдена")

        cursor.execute("DELETE FROM `клиенты` WHERE `ID_Клиента` = %s", (client_id,))
        conn.commit()
        return None
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.post("/cars/", response_model=CarResponse, status_code=status.HTTP_201_CREATED, tags=["Автомобили"])
def create_car(item: CarBase):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        query = "INSERT INTO `автомобили` (`Марка`, `Модель`, `Цена`) VALUES (%s, %s, %s)"
        values = (item.brand, item.model, item.price,)
        cursor.execute(query, values)
        conn.commit()
        return {**item.model_dump(), "car_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/cars/", response_model=List[CarResponse], tags=["Автомобили"])
def read_cars(limit: int = 100, offset: int = 0):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT `ID_Автомобиля` AS car_id, `Марка` AS brand, `Модель` AS model, `Цена` AS price FROM `автомобили` LIMIT %s OFFSET %s"
        cursor.execute(query, (limit, offset))
        return cursor.fetchall()
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/cars/{car_id}", response_model=CarResponse, tags=["Автомобили"])
def read_car(car_id: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT `ID_Автомобиля` AS car_id, `Марка` AS brand, `Модель` AS model, `Цена` AS price FROM `автомобили` WHERE `ID_Автомобиля` = %s"
        cursor.execute(query, (car_id,))
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=404, detail="Запись не найдена")
        return result
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.put("/cars/{car_id}", response_model=CarResponse, tags=["Автомобили"])
def update_car(car_id: int, item: CarBase):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT `ID_Автомобиля` FROM `автомобили` WHERE `ID_Автомобиля` = %s", (car_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Запись не найдена")

        query = "UPDATE `автомобили` SET `Марка` = %s, `Модель` = %s, `Цена` = %s WHERE `ID_Автомобиля` = %s"
        values = (item.brand, item.model, item.price, car_id)
        cursor.execute(query, values)
        conn.commit()
        return {**item.model_dump(), "car_id": car_id}
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.delete("/cars/{car_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Автомобили"])
def delete_car(car_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT `ID_Автомобиля` FROM `автомобили` WHERE `ID_Автомобиля` = %s", (car_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Запись не найдена")

        cursor.execute("DELETE FROM `автомобили` WHERE `ID_Автомобиля` = %s", (car_id,))
        conn.commit()
        return None
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.post("/test-drives/", response_model=TestDriveResponse, status_code=status.HTTP_201_CREATED, tags=["Тест-драйвы"])
def create_test_drive(item: TestDriveBase):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        query = "INSERT INTO `тест-драйв` (`ID_Клиента`, `ID_Автомобиля`, `Дата_Время`) VALUES (%s, %s, %s)"
        values = (item.client_id, item.car_id, item.date_time,)
        cursor.execute(query, values)
        conn.commit()
        return {**item.model_dump(), "test_drive_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/test-drives/", response_model=List[TestDriveResponse], tags=["Тест-драйвы"])
def read_test_drives(limit: int = 100, offset: int = 0):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT `ID_Поездки` AS test_drive_id, `ID_Клиента` AS client_id, `ID_Автомобиля` AS car_id, `Дата_Время` AS date_time FROM `тест-драйв` LIMIT %s OFFSET %s"
        cursor.execute(query, (limit, offset))
        return cursor.fetchall()
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/test-drives/{test_drive_id}", response_model=TestDriveResponse, tags=["Тест-драйвы"])
def read_test_drive(test_drive_id: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT `ID_Поездки` AS test_drive_id, `ID_Клиента` AS client_id, `ID_Автомобиля` AS car_id, `Дата_Время` AS date_time FROM `тест-драйв` WHERE `ID_Поездки` = %s"
        cursor.execute(query, (test_drive_id,))
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=404, detail="Запись не найдена")
        return result
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.put("/test-drives/{test_drive_id}", response_model=TestDriveResponse, tags=["Тест-драйвы"])
def update_test_drive(test_drive_id: int, item: TestDriveBase):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT `ID_Поездки` FROM `тест-драйв` WHERE `ID_Поездки` = %s", (test_drive_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Запись не найдена")

        query = "UPDATE `тест-драйв` SET `ID_Клиента` = %s, `ID_Автомобиля` = %s, `Дата_Время` = %s WHERE `ID_Поездки` = %s"
        values = (item.client_id, item.car_id, item.date_time, test_drive_id)
        cursor.execute(query, values)
        conn.commit()
        return {**item.model_dump(), "test_drive_id": test_drive_id}
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.delete("/test-drives/{test_drive_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Тест-драйвы"])
def delete_test_drive(test_drive_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT `ID_Поездки` FROM `тест-драйв` WHERE `ID_Поездки` = %s", (test_drive_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Запись не найдена")

        cursor.execute("DELETE FROM `тест-драйв` WHERE `ID_Поездки` = %s", (test_drive_id,))
        conn.commit()
        return None
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.post("/specs/", response_model=SpecCreate, status_code=status.HTTP_201_CREATED, tags=["Характеристики"])
def create_spec(item: SpecCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        query = "INSERT INTO `характеристики` (`ID_Автомобиля`, `VIN`, `Объем_двигателя`, `Мощность`) VALUES (%s, %s, %s, %s)"
        values = (item.car_id, item.vin, item.engine_volume, item.power,)
        cursor.execute(query, values)
        conn.commit()
        return {**item.model_dump(), "car_id": item.car_id}
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/specs/", response_model=List[SpecCreate], tags=["Характеристики"])
def read_specs(limit: int = 100, offset: int = 0):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT `ID_Автомобиля` AS car_id, `VIN` AS vin, `Объем_двигателя` AS engine_volume, `Мощность` AS power FROM `характеристики` LIMIT %s OFFSET %s"
        cursor.execute(query, (limit, offset))
        return cursor.fetchall()
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/specs/{car_id}", response_model=SpecCreate, tags=["Характеристики"])
def read_spec(car_id: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT `ID_Автомобиля` AS car_id, `VIN` AS vin, `Объем_двигателя` AS engine_volume, `Мощность` AS power FROM `характеристики` WHERE `ID_Автомобиля` = %s"
        cursor.execute(query, (car_id,))
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=404, detail="Запись не найдена")
        return result
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.put("/specs/{car_id}", response_model=SpecCreate, tags=["Характеристики"])
def update_spec(car_id: int, item: SpecBase):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT `ID_Автомобиля` FROM `характеристики` WHERE `ID_Автомобиля` = %s", (car_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Запись не найдена")

        query = "UPDATE `характеристики` SET `VIN` = %s, `Объем_двигателя` = %s, `Мощность` = %s WHERE `ID_Автомобиля` = %s"
        values = (item.vin, item.engine_volume, item.power, car_id)
        cursor.execute(query, values)
        conn.commit()
        return {**item.model_dump(), "car_id": car_id}
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.delete("/specs/{car_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Характеристики"])
def delete_spec(car_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT `ID_Автомобиля` FROM `характеристики` WHERE `ID_Автомобиля` = %s", (car_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Запись не найдена")

        cursor.execute("DELETE FROM `характеристики` WHERE `ID_Автомобиля` = %s", (car_id,))
        conn.commit()
        return None
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.post("/equipment/", response_model=EquipmentBase, status_code=status.HTTP_201_CREATED, tags=["Комплектация"])
def create_equipment(item: EquipmentBase):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        query = "INSERT INTO `комплектация` (`ID_Автомобиля`, `ID_Опции`) VALUES (%s, %s)"
        cursor.execute(query, (item.car_id, item.option_id))
        conn.commit()
        return item
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/equipment/", response_model=List[EquipmentBase], tags=["Комплектация"])
def read_equipments(car_id: Optional[int] = None, limit: int = 100, offset: int = 0):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        if car_id is None:
            query = "SELECT `ID_Автомобиля` AS car_id, `ID_Опции` AS option_id FROM `комплектация` LIMIT %s OFFSET %s"
            cursor.execute(query, (limit, offset))
        else:
            query = "SELECT `ID_Автомобиля` AS car_id, `ID_Опции` AS option_id FROM `комплектация` WHERE `ID_Автомобиля` = %s LIMIT %s OFFSET %s"
            cursor.execute(query, (car_id, limit, offset))
        return cursor.fetchall()
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/equipment/{car_id}/{option_id}", response_model=EquipmentBase, tags=["Комплектация"])
def read_equipment(car_id: int, option_id: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT `ID_Автомобиля` AS car_id, `ID_Опции` AS option_id FROM `комплектация` WHERE `ID_Автомобиля` = %s AND `ID_Опции` = %s"
        cursor.execute(query, (car_id, option_id))
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=404, detail="Запись не найдена")
        return result
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.put("/equipment/{car_id}/{option_id}", response_model=EquipmentBase, tags=["Комплектация"])
def update_equipment(car_id: int, option_id: int, item: EquipmentBase):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT `ID_Автомобиля` FROM `комплектация` WHERE `ID_Автомобиля` = %s AND `ID_Опции` = %s",
                       (car_id, option_id))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Запись не найдена")

        query = "UPDATE `комплектация` SET `ID_Автомобиля` = %s, `ID_Опции` = %s WHERE `ID_Автомобиля` = %s AND `ID_Опции` = %s"
        cursor.execute(query, (item.car_id, item.option_id, car_id, option_id))
        conn.commit()
        return item
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()


@app.delete("/equipment/{car_id}/{option_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Комплектация"])
def delete_equipment(car_id: int, option_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT `ID_Автомобиля` FROM `комплектация` WHERE `ID_Автомобиля` = %s AND `ID_Опции` = %s",
                       (car_id, option_id))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Запись не найдена")

        cursor.execute("DELETE FROM `комплектация` WHERE `ID_Автомобиля` = %s AND `ID_Опции` = %s", (car_id, option_id))
        conn.commit()
        return None
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Ошибка БД: {err}")
    finally:
        cursor.close()
        conn.close()



if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
