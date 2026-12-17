# Практическая работа №2. Вариант 14

Мищенкова Елизавета Александровна, ИКБО-17-25.

## Общее описание

CLI-программа на Python строит граф зависимостей Maven. Данные берутся из
XML-файлов POM по HTTP или из локального тестового JSON. Для получения
зависимостей не используются Maven и сторонние библиотеки.

## Настройки

Файл JSON содержит пять параметров:

| Ключ | Назначение |
|---|---|
| package | groupId:artifactId для Maven или имя A-Z для теста |
| repository | URL Maven-репозитория или путь к тестовому JSON |
| test_mode | true — локальный режим, false — Maven |
| version | Версия пакета |
| max_depth | Максимальная глубина от 0 до 100 |

Пути к тестовым файлам задаются относительно корня проекта.
При глубине 0 граф содержит только исходный пакет. Некорректные параметры
вызывают сообщение об ошибке и ненулевой код завершения.

## Запуск

Требуется Python 3 с Tkinter (обычно входит в установку Python для Windows).
Сторонние Python-библиотеки не нужны. Сборка не требуется.

```powershell
python -m src.main --config examples/a.json --stage 1
python -m src.main --config examples/a.json --stage 2
python -m src.main --config examples/a.json --stage 3
python -m src.main --config examples/a.json --stage 4
python -m src.main --config examples/a.json --stage 5
python -m unittest discover -s tests -v
```

Вместо `python -m src.main` можно использовать `run.bat` (Windows)
или `./run.sh` (Linux). Опция `--no-gui` отключает графическое окно.
Опция `--output` задает имя файла PlantUML (по умолчанию graph.puml).

## Этапы

1. `config.py`: `load_config` загружает JSON и проверяет типы,
   `validate_source` проверяет имя пакета, версию и источник.
2. `repository.py`: `MavenRepository.dependencies` загружает POM по URL
   с учетом версии, `parse_pom` извлекает зависимости, `resolve` подставляет
   свойства, `dep_key` формирует координаты. `TestRepository.dependencies`
   возвращает соседей из локального JSON.
3. `graph.py`: `build_graph` рекурсивно обходит граф в глубину (DFS).
   Словарь visited хранит максимальную оставшуюся глубину посещения.
   Это исключает бесконечные циклы и позволяет раскрыть вершину повторно,
   если найден более короткий путь.
4. `reverse_graph` меняет направление ребер, `reverse_dependencies`
   использует тот же DFS для поиска потребителей пакета. В тестовом режиме
   анализируется весь локальный репозиторий; для Maven только собранный граф.
5. `visual.py`: `plantuml` формирует текст диаграммы, `save_diagram` сохраняет
   его, `positions` вычисляет координаты, `draw_edge` рисует стрелки,
   `show_graph` показывает граф в окне Tkinter. `main.py` содержит CLI:
   `arguments` читает опции, `run` выбирает этап, `main` обрабатывает ошибки.

## Примеры

Тестовый репозиторий: A -> B,C; B -> D; C -> D,A; E -> A.

```powershell
python -m src.main --config examples/a.json
python -m src.main --config examples/b.json
python -m src.main --config examples/c.json
```

Для A ожидаются вершины A, B, C, D и пять ребер. Для B — B, D и одно ребро.
Для C — C, D, A, B; цикл C -> A -> C сохраняется без зацикливания обхода.
Обратные зависимости A: C, E и другие достижимые потребители по обратным ребрам.

## Сравнение с Maven

Подготовлены конфигурации для трех реальных пакетов:

```powershell
python -m src.main --config examples/junit.json
python -m src.main --config examples/hamcrest-core.json
python -m src.main --config examples/commons-io.json
```

Для сравнения в проекте с установленным Maven выполнить:

```powershell
mvn -f examples/pom.xml dependency:tree
```

Ожидаемая compile/runtime зависимость junit:4.13.2 — hamcrest-core:1.3.
Для hamcrest-core:1.3 и commons-io:2.11.0 ожидается отсутствие обязательных
compile/runtime зависимостей. Это ожидаемые результаты, а не журнал запуска.
Maven может выводить дополнительные scope, применять исключения, наследование
POM, разрешение конфликтов версий и импорт BOM. Учебная реализация поддерживает
явные версии и локальные свойства/dependencyManagement, но не полный алгоритм
Maven. Неопределенные версии и диапазоны сообщаются как ошибка.
Обратные зависимости всего Maven Central не перечисляются: для этого нужен
полный индекс репозитория. Тестовый режим поддерживает полный обратный обход.

## Проверка


Выполнено 9 тестовых методов unittest. Все тесты успешно пройдены.

Проверена визуализация графов для трех тестовых пакетов и трех реальных пакетов Maven: JUnit, Hamcrest Core и Commons IO.

Проведено сравнение результатов со штатным инструментом Maven с помощью команды `dependency:tree`. Названия и версии пакетов совпадают. Команда завершилась со статусом BUILD SUCCESS.
