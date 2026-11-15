-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Хост: 127.0.0.1
-- Время создания: Ноя 08 2026 г., 12:33
-- Версия сервера: 10.11.16-MariaDB
-- Версия PHP: 8.3.36

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- База данных: `avtosalon`
--

-- --------------------------------------------------------

--
-- Структура таблицы `доп. опции`
--

CREATE TABLE `доп. опции` (
  `ID_Опции` int(11) NOT NULL,
  `Название_опции` varchar(150) NOT NULL,
  `Стоимость` decimal(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Структура таблицы `клиенты`
--

CREATE TABLE `клиенты` (
  `ID_Клиента` int(11) NOT NULL,
  `ФИО` varchar(150) NOT NULL,
  `Телефон` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Структура таблицы `комплектация`
--

CREATE TABLE `комплектация` (
  `ID_Автомобиля` int(11) NOT NULL,
  `ID_Опции` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Структура таблицы `автомобили`
--

CREATE TABLE `автомобили` (
  `ID_Автомобиля` int(11) NOT NULL,
  `Марка` varchar(100) NOT NULL,
  `Модель` varchar(100) NOT NULL,
  `Цена` decimal(12,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Структура таблицы `тест-драйв`
--

CREATE TABLE `тест-драйв` (
  `ID_Поездки` int(11) NOT NULL,
  `ID_Клиента` int(11) NOT NULL,
  `ID_Автомобиля` int(11) NOT NULL,
  `Дата_Время` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Структура таблицы `характеристики`
--

CREATE TABLE `характеристики` (
  `ID_Автомобиля` int(11) NOT NULL,
  `VIN` varchar(17) NOT NULL,
  `Объем_двигателя` decimal(4,1) NOT NULL,
  `Мощность` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Индексы сохранённых таблиц
--

--
-- Индексы таблицы `доп. опции`
--
ALTER TABLE `доп. опции`
  ADD PRIMARY KEY (`ID_Опции`);

--
-- Индексы таблицы `клиенты`
--
ALTER TABLE `клиенты`
  ADD PRIMARY KEY (`ID_Клиента`);

--
-- Индексы таблицы `комплектация`
--
ALTER TABLE `комплектация`
  ADD PRIMARY KEY (`ID_Автомобиля`,`ID_Опции`),
  ADD KEY `fk_komplekt_opcii` (`ID_Опции`);

--
-- Индексы таблицы `автомобили`
--
ALTER TABLE `автомобили`
  ADD PRIMARY KEY (`ID_Автомобиля`);

--
-- Индексы таблицы `тест-драйв`
--
ALTER TABLE `тест-драйв`
  ADD PRIMARY KEY (`ID_Поездки`),
  ADD KEY `fk_testdrive_klient` (`ID_Клиента`),
  ADD KEY `fk_testdrive_avto` (`ID_Автомобиля`);

--
-- Индексы таблицы `характеристики`
--
ALTER TABLE `характеристики`
  ADD PRIMARY KEY (`ID_Автомобиля`);

--
-- AUTO_INCREMENT для сохранённых таблиц
--

--
-- AUTO_INCREMENT для таблицы `доп. опции`
--
ALTER TABLE `доп. опции`
  MODIFY `ID_Опции` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT для таблицы `клиенты`
--
ALTER TABLE `клиенты`
  MODIFY `ID_Клиента` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT для таблицы `автомобили`
--
ALTER TABLE `автомобили`
  MODIFY `ID_Автомобиля` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT для таблицы `тест-драйв`
--
ALTER TABLE `тест-драйв`
  MODIFY `ID_Поездки` int(11) NOT NULL AUTO_INCREMENT;

--
-- Ограничения внешнего ключа сохраненных таблиц
--

--
-- Ограничения внешнего ключа таблицы `комплектация`
--
ALTER TABLE `комплектация`
  ADD CONSTRAINT `fk_komplekt_avto` FOREIGN KEY (`ID_Автомобиля`) REFERENCES `автомобили` (`ID_Автомобиля`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_komplekt_opcii` FOREIGN KEY (`ID_Опции`) REFERENCES `доп. опции` (`ID_Опции`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Ограничения внешнего ключа таблицы `тест-драйв`
--
ALTER TABLE `тест-драйв`
  ADD CONSTRAINT `fk_testdrive_avto` FOREIGN KEY (`ID_Автомобиля`) REFERENCES `автомобили` (`ID_Автомобиля`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_testdrive_klient` FOREIGN KEY (`ID_Клиента`) REFERENCES `клиенты` (`ID_Клиента`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Ограничения внешнего ключа таблицы `характеристики`
--
ALTER TABLE `характеристики`
  ADD CONSTRAINT `fk_harakteristiki_avto` FOREIGN KEY (`ID_Автомобиля`) REFERENCES `автомобили` (`ID_Автомобиля`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
