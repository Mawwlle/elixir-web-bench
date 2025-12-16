# elixir-web-bench

![License](https://img.shields.io/github/license/Mawwlle/elixir-web-bench?style=flat&logo=opensourceinitiative&logoColor=white&color=blue) [![OSA-improved](https://img.shields.io/badge/improved%20by-OSA-yellow)](https://github.com/aimclub/OSA)

Собрано с использованием:

![FastAPI](https://img.shields.io/badge/FastAPI-009688.svg?style=flat&logo=FastAPI&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243.svg?style=flat&logo=NumPy&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063.svg?style=flat&logo=Pydantic&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB.svg?style=flat&logo=Python&logoColor=white)

---

## Обзор

Этот проект предоставляет простой бенчмарк, который позволяет разработчикам оценить, как веб-служба на Elixir сопоставляется с аналогичной реализацией на Python в типичных сценариях запросов. Предоставляя готовые к запуску примеры и понятные результаты, он помогает командам принимать обоснованные решения о компромиссах между производительностью и удобством разработки при выборе языка для бекенда.

> ❗ **О качестве кода** – Бенчмарк-приложения преднамеренно _не_ являются высокооптимизированными или готовыми к продакшену. В реальных проектах редко встречается идеальный код, поэтому примеры имитируют повседневные условия: «быстро и грязно», но работает. Цель – сравнить фреймворки, а не показать образцовый стиль программирования.

---

## Содержание

- [Обзор](#overview)
- [Ключевые возможности](#core-features)
- [Установка](#installation)
- [Начало работы](#getting-started)
- [Результаты](#results)
- [Вклад](#contributing)
- [Лицензия](#license)
- [Цитирование](#citation)

---

## Ключевые возможности

1. **Две веб-службы на Elixir и Python бок о бок**: Полностью реализованные приложения Phoenix (Elixir) и FastAPI (Python) предоставляют идентичные эндпойнты `/hello`, `/user/{id}` и `/aggregation`, что обеспечивает честное сравнение «яблоко к яблоку».
2. **Воспроизводимый слой базы данных**: Файл Docker-Compose поднимает экземпляр PostgreSQL с предварительно загруженными данными пользователей через Elixir mix seeds, гарантируя, что обе службы обращаются к одной и той же выборке в одинаковых условиях.
3. **Представительные нагрузки эндпойнтов**: Бенчмарк охватывает три уровня нагрузки — статический текст, выборка одной строки и агрегация в памяти, – чтобы измерить накладные расходы фреймворка, производительность I/O и вычислительно-ёмкие операции соответственно.
4. **Процесс нагрузочного тестирования**: Предоставлены пошаговые команды `wrk` (высокая параллельность, по 30 секунд) для получения метрик пропускной способности и задержки для каждого эндпойнта на обеих технологиях.

---

## Установка

Предварительное условие: **Python ≥ 3.13**

1. Клонируйте репозиторий:

   ```bash
   git clone https://github.com/Mawwlle/elixir-web-bench
   ```

2. Перейдите в каталог проекта:

   ```bash
   cd elixir-web-bench
   ```

3. Установите зависимости:

   ```bash
   pip install -r requirements.txt
   ```

---

## Начало работы

Запустите бенчмарк локально и воспроизведите нагрузочные тесты, показанные ниже.

1. Запустите PostgreSQL (требуется Docker):

   ```bash
   # из корня проекта
   docker compose up -d
   ```

2. Запустите приложение Elixir (Phoenix):

   ```bash
   cd benchmark_app_ex

   # заполнить базу данных
   mix run priv/repo/seeds.exs

   # собрать релиз
   MIX_ENV=prod mix release

   # запустить релиз (порт 4000 ожидается командами wrk ниже)
   PORT=4000 \
   MIX_ENV=prod PHX_SERVER=true \
   DATABASE_URL=postgres://benchmark_user:benchmark_pass@localhost:5432/benchmark_prod \
   SECRET_KEY_BASE=rZuPl/XI5PYgnbQEtLzvPBuk6HulNpLypaYCpIous08saQ6EgUyU3LXNIedXOBry \
   _build/prod/rel/benchmark_app_ex/bin/benchmark_app_ex start
   ```

3. (Необязательно) Запустите те же нагрузочные тесты `wrk`:

   ```bash
   # Простое «hello world»
   wrk -t12 -c400 -d30s http://localhost:4000/hello

   # Простой запрос к БД
   wrk -t12 -c400 -d30s http://localhost:4000/user/1

   # Сложная агрегация
   wrk -t12 -c400 -d30s http://localhost:4000/aggregation
   ```

Сопоставимая реализация на FastAPI включена в репозиторий; вы можете использовать те же команды `wrk` против её эндпойнтов для сравнения результатов.

---

## Результаты

Все числа получены на **MacBook Air M3** с использованием команд `wrk`, приведённых выше.

![Base performance comparing](./results/base_performance.png)
![Data transfer](./results/additional_data.png)

Хотя FastAPI, безусловно, можно дополнительно оптимизировать (основной рабочий язык автора – Python!), предварительные данные уже демонстрируют преимущество Phoenix в сценариях с высокой конкуренцией. Эксперимент умышленно _не_ пытался микро-тюнинговать ни один из стеков — помните, задача заключалась в том, чтобы показать «из коробки» опыт разработчика и производительность.

> «Возможно, было бы справедливее противопоставить Elixir фреймворку Django, но результаты, вероятно, показали бы ту же тенденцию». – оригинальный автор

---

## Вклад

• **[Сообщить об ошибке](https://github.com/Mawwlle/elixir-web-bench/issues)** – отправляйте баги или запросы новых функций.

• **[Прислать Pull Request](https://github.com/Mawwlle/elixir-web-bench/tree/master/.github/CONTRIBUTING.md)** – узнайте больше о том, как внести вклад в elixir-web-bench.

---

## Лицензия

Этот проект лицензируется по лицензии Apache 2.0. Подробнее см. файл [LICENSE](https://github.com/Mawwlle/elixir-web-bench/tree/master/LICENSE).

---

## Цитирование

Если вы используете это программное обеспечение, пожалуйста, цитируйте его следующим образом.

### APA

Mawwlle (2025). *elixir-web-bench repository* [Computer software]. https://github.com/Mawwlle/elixir-web-bench

### BibTeX

```bibtex
@misc{elixir-web-bench,
  author       = {Mawwlle},
  title        = {elixir-web-bench repository},
  year         = {2025},
  publisher    = {GitHub},
  howpublished = {\url{https://github.com/Mawwlle/elixir-web-bench}},
  url          = {https://github.com/Mawwlle/elixir-web-bench}
}
```

---