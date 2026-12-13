from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from sqlalchemy import create_engine, Integer, String, Numeric, ForeignKey, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Avtosalon(DeclarativeBase):
    pass


class Equipment(Avtosalon):
    __tablename__ = "комплектация"

    car_id: Mapped[int] = mapped_column(
        "ID_Автомобиля", ForeignKey("автомобили.ID_Автомобиля", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True
    )
    option_id: Mapped[int] = mapped_column(
        "ID_Опции", ForeignKey("доп. опции.ID_Опции", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True
    )


class Option(Avtosalon):
    __tablename__ = "доп. опции"

    option_id: Mapped[int] = mapped_column("ID_Опции", Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column("Название_опции", String(150), nullable=False)
    price: Mapped[Decimal] = mapped_column("Стоимость", Numeric(10, 2), nullable=False)

    cars: Mapped[List["Car"]] = relationship(
        secondary="комплектация", back_populates="options", passive_deletes=True
    )


class Client(Avtosalon):
    __tablename__ = "клиенты"

    client_id: Mapped[int] = mapped_column("ID_Клиента", Integer, primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column("ФИО", String(150), nullable=False)
    phone: Mapped[str] = mapped_column("Телефон", String(20), nullable=False)

    test_drives: Mapped[List["TestDrive"]] = relationship(
        back_populates="client", cascade="all, delete-orphan", passive_deletes=True
    )


class Car(Avtosalon):
    __tablename__ = "автомобили"

    car_id: Mapped[int] = mapped_column("ID_Автомобиля", Integer, primary_key=True, autoincrement=True)
    brand: Mapped[str] = mapped_column("Марка", String(100), nullable=False)
    model: Mapped[str] = mapped_column("Модель", String(100), nullable=False)
    price: Mapped[Decimal] = mapped_column("Цена", Numeric(12, 2), nullable=False)

    specs: Mapped[Optional["CarSpec"]] = relationship(
        back_populates="car", uselist=False, cascade="all, delete-orphan", passive_deletes=True
    )
    options: Mapped[List[Option]] = relationship(
        secondary="комплектация", back_populates="cars", passive_deletes=True
    )
    test_drives: Mapped[List["TestDrive"]] = relationship(
        back_populates="car", cascade="all, delete-orphan", passive_deletes=True
    )


class CarSpec(Avtosalon):
    __tablename__ = "характеристики"

    car_id: Mapped[int] = mapped_column(
        "ID_Автомобиля", ForeignKey("автомобили.ID_Автомобиля", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True
    )
    vin: Mapped[str] = mapped_column("VIN", String(17), nullable=False)
    engine_volume: Mapped[Decimal] = mapped_column("Объем_двигателя", Numeric(4, 1), nullable=False)
    power: Mapped[int] = mapped_column("Мощность", Integer, nullable=False)

    car: Mapped[Car] = relationship(back_populates="specs")


class TestDrive(Avtosalon):
    __tablename__ = "тест-драйв"

    test_drive_id: Mapped[int] = mapped_column("ID_Поездки", Integer, primary_key=True, autoincrement=True)
    client_id: Mapped[int] = mapped_column(
        "ID_Клиента", ForeignKey("клиенты.ID_Клиента", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    car_id: Mapped[int] = mapped_column(
        "ID_Автомобиля", ForeignKey("автомобили.ID_Автомобиля", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False
    )
    date_time: Mapped[datetime] = mapped_column("Дата_Время", DateTime, nullable=False)

    client: Mapped[Client] = relationship(back_populates="test_drives")
    car: Mapped[Car] = relationship(back_populates="test_drives")


if __name__ == "__main__":
    DATABASE_URL = "mysql+pymysql://root:@127.0.0.1:3306/avtosalon_orm"

    engine = create_engine(DATABASE_URL, echo=True)

    print("Создаем таблицы в базе данных")
    Avtosalon.metadata.create_all(engine)
    print("Все таблицы и связи успешно созданы")
