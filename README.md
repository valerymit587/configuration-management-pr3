# Практическая работа №3 — вариант 16

Ассемблер CSV и интерпретатор УВМ. Python 3.9+, сторонние библиотеки не нужны.
Запускайте команды из корня проекта. Сборка Python не требуется.

## Формат CSV и команды

Одна строка — одна команда, без заголовка. Числа десятичные или 0xHEX.
M[x] — ячейка памяти по адресу x.

| CSV | Код A | Размер | Действие |
|---|---:|---:|---|
| LOAD,B,C | 2 | 5 | M[C] = B |
| READ,B,C,D | 15 | 5 | M[B] = M[M[C]+D] |
| WRITE,B,C | 11 | 4 | M[M[B]] = M[C] |
| BSWAP,B,C,D | 8 | 5 | M[M[B]+C] = bswap(M[D]) |

Поля B,C,D упаковываются начиная с бита 4 согласно спецификации.
Порядок байтов машинного кода — little-endian. Разрядность данных для
bswap принята равной 32 битам (методичка её не уточняет).
Память общая: 2048 целочисленных ячеек, код загружается с адреса 0,
один байт кода на ячейку; данные занимают ячейки той же памяти.
В примерах данные размещены отдельно от области кода.

## Этап 1 — поля команд

    python -m src.assembler examples/spec.csv spec.bin --stage 1 --test

Вывод: A=2, B=723, C=316; A=15, B=275, C=366, D=280;
A=11, B=144, C=357; A=8, B=207, C=22, D=655.
На этапе 1 бинарный файл не создаётся.

## Этап 2 — машинный код

    python -m src.assembler examples/spec.csv spec.bin --test

Четыре команды, 19 байт. Все четыре последовательности совпадают с методичкой.
Аргументы: исходный CSV, выходной бинарный файл, --test для вывода,
--stage 1 или 2 (по умолчанию 2).

## Этап 3 — копирование массива

    python -m src.assembler examples/copy.csv copy.bin
    python -m src.interpreter copy.bin copy.xml 1100 1102
    type copy.xml

Ожидаемые значения: 12, 34, 56. Аргументы интерпретатора: бинарный файл,
выходной XML, начальный и конечный адреса (включительно).

## Этап 4 — АЛУ

    python -m src.assembler examples/alu.csv alu.bin
    python -m src.interpreter alu.bin alu.xml 1000 1000
    type alu.xml

258 = 0x00000102 превращается в 0x02010000 = 33619968.

## Этап 5 — три вектора

    python -m src.assembler examples/vector1.csv vector1.bin
    python -m src.interpreter vector1.bin vector1.xml 1000 1009
    type vector1.xml
    python -m src.assembler examples/vector2.csv vector2.bin
    python -m src.interpreter vector2.bin vector2.xml 1000 1009
    type vector2.xml
    python -m src.assembler examples/vector3.csv vector3.bin
    python -m src.interpreter vector3.bin vector3.xml 1000 1009
    type vector3.xml

Каждый пример меняет порядок байтов десяти элементов на месте.

## Функции

- isa.SPECS: коды, размеры, ширины полей.
- assembler.parse / parse_row: чтение CSV, проверка операндов, кортежи полей.
- assembler.encode: упаковка полей в байты.
- interpreter.decode: извлечение полей из общей памяти.
- interpreter.checked_address: проверка вычисленного адреса.
- interpreter.execute: выполнение команды.
- interpreter.bswap: перестановка четырёх байтов.
- interpreter.run: загрузка и цикл исполнения.
- interpreter.dump: экспорт диапазона в XML.
- main в каждом модуле: интерфейс командной строки.

## Тесты и Git

    python -m unittest discover -s tests -v
    git log --oneline

run.bat запускает тесты. Бинарные файлы и дампы исключены из Git.
Локальная история пяти этапов включена в архив. Для сдачи необходимо
опубликовать репозиторий в своём аккаунте Git-сервиса.
