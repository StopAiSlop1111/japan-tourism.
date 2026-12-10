# Как собрать отчёт в Power BI — пошагово (≈3–4 часа)

Меню даны на английском (в скобках — русский интерфейс). Весь код копируйте из файлов проекта, ничего не набирайте вручную.

---
## Шаг 0. Подготовка (10 мин)
1. Установите **Power BI Desktop** из Microsoft Store (обновляется сам).
2. Распакуйте архив в **`C:\japan-tourism\`** (путь без русских букв и пробелов).
3. Откройте Power BI Desktop → пустой отчёт.
4. **File → Options and settings → Options** (Файл → Параметры):
   - *Current file → Regional settings* → **English (United States)** — иначе точка в числах будет прочитана неверно.
   - *Current file → Data load* → снимите галочку **Autodetect new relationships** (связи сделаем сами).
   - *Current file → Privacy* → **Ignore the Privacy levels** (иначе будет ошибка *Formula.Firewall*, т.к. мы соединяем файл и веб-источник).
   - *Preview features* → включите **Power BI Project (.pbip) save option** (если есть такой пункт) → перезапустите программу.
5. Сразу сохраните: **File → Save as** → тип **Power BI project (*.pbip)** → `C:\japan-tourism\report\Japan_Tourism.pbip`. Дальше просто Ctrl+S.

---
## Шаг 1. Power Query — загрузка и очистка данных (45 мин)
**Home → Transform data** (Главная → Преобразовать данные). Откроется редактор Power Query.

### 1.1. Три параметра
**Home → Manage Parameters → New Parameter** (Управление параметрами → Создать):
| Name | Type | Current Value |
|---|---|---|
| `ProjectFolder` | Text | `C:\japan-tourism\` (обязательно с `\` в конце) |
| `FirstYear` | Decimal Number | `2015` |
| `LastYear` | Decimal Number | `2025` |

### 1.2. Запросы из файлов `powerquery\*.m`
Для каждого запроса по порядку:
1. **Home → New Source → Blank Query** (Создать источник → Пустой запрос).
2. **Home → Advanced Editor** (Расширенный редактор) → удалите всё → вставьте **весь** текст файла → **Done**.
3. Справа в *Query Settings* → *Name* — впишите имя **точно** как в таблице.
4. Для запросов с ❌: правой кнопкой по запросу слева → снимите **Enable load** (Включить загрузку).

| № | Имя запроса | Файл | Загружать? | Что увидите |
|---|---|---|---|---|
| 1 | `MarketMap` | `01_MarketMap.m` | ❌ | 54 строки: японские названия → английские |
| 2 | `DimMarket` | `02_DimMarket.m` | ✅ | 46 стран/групп |
| 3 | `fnParseJntoSheet` | `03_fnParseJntoSheet.m` | — | иконка *fx* и поля «Sheet, Year» — это функция, так и должно быть, ничего не вводите |
| 4 | `JntoRaw` | `04_JntoRaw.m` | ❌ | длинная таблица LabelJP–Date–Arrivals–Market |
| 5 | `FactFX` | `05_FactFX.m` | ✅ | 132 строки: дата и курс |
| 6 | `FactArrivals` | `06_FactArrivals.m` | ✅ | 5 988 строк |
| 7 | `QA_TotalCheck` | `07_QA_TotalCheck.m` | ❌ | **пустая таблица = всё сходится** |
| 8 | `Headlines` | `08_Headlines.m` | ✅ | 545 заголовков |

**Если ошибка:**
- *Could not find file* → проверьте `ProjectFolder` и что файл `data\raw\jnto_visitor_arrivals_2003_2026.xlsx` на месте.
- *FactFX: нет доступа к web* → в `05_FactFX.m` замените строку `Source = ...Web.Contents...` на строку из комментария «Offline alternative» (файл `data\raw\fred_EXJPUS.csv`).
- *Expression.Error: The import fnParseJntoSheet matches no exports* → имя функции написано не точно.
- *Formula.Firewall* → шаг 0.4, Ignore the Privacy levels.

5. Сделайте скриншоты **Advanced Editor** для `fnParseJntoSheet` и `FactArrivals` (для слайда 3 и README).
6. **Home → Close & Apply** (Закрыть и применить).

---
## Шаг 2. Таблица дат и связи (15 мин)
### 2.1. DimDate
1. Вкладка **Modeling → New table** (Моделирование → Создать таблицу) → вставьте текст из `dax\01_DimDate_calculated_table.dax` (от `DimDate =` до конца скобок) → Enter.
2. Выделите таблицу DimDate → **Table tools → Mark as date table** → колонка **Date** → OK.
3. Выделите колонку `Month` → **Column tools → Sort by column → MonthNo** (чтобы месяцы шли Jan, Feb… а не по алфавиту).
4. Колонкам `Year` (DimDate) — **Column tools → Summarization → Don't summarize**.

### 2.2. Связи
Слева иконка **Model view** (Модель). Перетащите поле на поле:
| Из (сторона «1») | В (сторона «*») |
|---|---|
| `DimMarket[Market]` | `FactArrivals[Market]` |
| `DimDate[Date]` | `FactArrivals[Date]` |
| `DimDate[Date]` | `FactFX[Date]` |
Двойной клик по линии связи → проверьте: **Cardinality = Many to one (*:1)**, **Cross filter direction = Single**.
`Headlines` ни с чем не связывайте. Если Power BI создал другие связи — удалите (правой кнопкой → Delete).

5. Скрыть ключи в фактах: правой кнопкой по `FactArrivals[Market]`, `FactArrivals[Date]`, `FactFX[Date]` → **Hide in report view**. (В отчёте берите страну из DimMarket, даты из DimDate.)
6. Скриншот всей Model view → `screenshots\model_view.png`.

---
## Шаг 3. Меры DAX (30 мин)
1. **Home → Enter data** (Ввести данные) → имя таблицы `_Measures` → **Load**.
2. Откройте `dax\02_measures.dax`. Для **каждой** меры (блок от `Имя =` до следующего комментария):
   правой кнопкой по `_Measures` → **New measure** → вставьте → Enter → внизу ленты **Measure tools → Format** — формат из комментария над мерой (`#,0` = целое с разделителями, `0.0%` = процент).
3. Когда меры созданы, удалите колонку `Column1` в `_Measures` — таблица станет «папкой мер» (значок калькулятора).
4. **Проверка** — вставьте визуал **Table**: `DimDate[Year]`, `Arrivals`, `Arrivals YoY %`, `Recovery vs 2019 %`, `Avg JPY per USD`. Должно быть:

| Year | Arrivals | YoY | vs 2019 | JPY |
|---|---|---|---|---|
| 2019 | 31,882,049 | +2.2% | 100.0% | 109.0 |
| 2021 | 245,862 | −94.0% | 0.8% | 109.8 |
| 2025 | 42,683,301 | +15.8% | 133.9% | 149.6 |

   Таблица `DimMarket[Market]` + `Arrivals` + `Market share %` + `Market rank` с фильтром Year = 2025: South Korea 1 (22.2 %), China 2 (21.3 %), Taiwan 3. Если не совпадает — ошибка в связи или мере. Потом удалите проверочные таблицы.

5. **Обязательное задание «ошибка ИИ»:** спросите ChatGPT (промпт — в `BUILD_GUIDE.md` §3), вставьте его меру как новую, сравните с `Recovery vs 2019 %` для апреля 2025 (верно: **133.6 %**). Скриншот ошибки → запись 10 в `docs\AI_USE_LOG.md`. Неверную меру потом удалите.

---
## Шаг 4. Страницы отчёта (1,5 часа)
Общие правила: **View → Themes** — светлая тема; одинаковые цвета регионов на всех страницах (Asia синий `#257DE0`, Europe зелёный `#00B894`, North America оранжевый `#F47230`); **заголовок = вывод**, а не «Диаграмма 1» (Format visual → General → Title).
Переименуйте страницы (двойной клик по вкладке внизу).

### Страница 1 «Overview»
1. **Срезы (Slicer)** в один ряд сверху: `DimDate[Year]` (стиль *Between*), `DimMarket[Region]`, `DimMarket[Market]` (*Dropdown*).
2. **Карточки (Card)**: `Arrivals`, `Arrivals YoY %`, `Recovery vs 2019 %`, `Avg JPY per USD`. В новых версиях можно один визуал *Card (new)* с четырьмя мерами.
3. **Column chart**: X-axis — `DimDate[Year]`, ниже в той же ячейке `DimDate[Month]`; Y-axis — `Arrivals`. Появятся стрелки **drill down** (↓ — включить режим, ⇊ — следующий уровень). Заголовок: «From 31.9 M (2019) to 0.25 M (2021) to a record 42.7 M (2025)».
4. **Line chart с аномалиями**: X-axis — `DimDate[Date]`, нажмите стрелку у поля → выберите **Date** (не *Date Hierarchy*); Y-axis — `Arrivals`. Панель **Analytics** (значок лупы) → **Find anomalies** → On, Sensitivity ~70 %. Наведите на точки и проверьте: в нашем ряду модель НЕ отмечает ни одного месяца даже при 95–100 % (подстраивается под COVID-провал) — это записано в AI-логе №10a. Важно: без Legend, одна мера.
5. **100% stacked column**: X — `DimDate[Year]`, Y — `Arrivals`, Legend — `DimMarket[Region]`. Заголовок: «Asia gives 79 % of visitors, down from 84 % in 2019».

### Страница 2 «Markets & drivers»
6. **Table**: `DimMarket[Market]`, `Arrivals`, `Market share %`, `Market rank`, `Recovery vs 2019 %`; фильтр визуала Year = 2025; сортировка по Arrivals. Для `Recovery vs 2019 %`: стрелка у поля → **Conditional formatting → Font color** → правила: < 1 красный, ≥ 1 зелёный.
7. **Decomposition Tree** (раздел AI-визуалов): *Analyze* — `Arrivals`; *Explain by* — `DimMarket[Region]`, `DimMarket[Market]`, `DimDate[Season]`, `DimDate[Month]`. Срез года = 2025. Нажмите «+» у корня → Region → «+» у Asia → **High value** (это AI-split — Power BI сам выбирает самый сильный разрез).
8. **Key Influencers**: *Analyze* — `FactArrivals[Vs2019]`; *Explain by* — `DimMarket[Region]`, `DimDate[Year]`, `DimDate[Season]`, `FactArrivals[JPY_per_USD]`. В фильтре визуала: `Vs2019` **is not blank**. Вверху визуала выберите «What influences Vs2019 to be **Below 2019**». Визуал фильтруется срезом года = 2025: 540 строк, 45 ниже 2019. Ожидаемо: Asia ×≈2, осень ×2, Other ×≈11 (проверено в pandas).
9. **Два Line chart друг под другом** (не один с двумя осями!): `DimDate[Date]` + `Arrivals` и `DimDate[Date]` + `Avg JPY per USD`. Рядом **Text box**: «Yen 37 % weaker than in 2019. Correlation +0.74 in 2023–25 but −0.58 in 2015–19 → not a stable link, not proof of a cause.»
10. **Scatter chart**: X — `Avg JPY per USD`, Y — `Arrivals`, Values/Details — `DimDate[YearMonth]`, Legend — `DimDate[Period]`.

Возле каждого AI-визуала — **Text box** с объяснением (что показывает + «correlation is not causation»). Тексты-образцы — `DEFENCE_SCRIPT.md`, часть 4.

### Страница 3 «News sentiment (Python)»
11. Карточки: `Headlines count`, `Average sentiment`, `Share of positive headlines %`, `Share of negative headlines %`.
12. Column chart: X — `Headlines[Month]` (выберите *Month*, не hierarchy), Y — `Average sentiment`.
13. Bar chart: Y — `Headlines[query]`, X — `Average sentiment`.
14. Bar chart: Y — `Headlines[source]`, X — `Average sentiment`; Filters → `source` → **Top N = 10 by `Headlines count`**.
15. Table: `date`, `source`, `headline`, `compound` + срез `Headlines[label]`.

Итого 14+ визуалов, 3 AI-визуала, срезы, drill-down — все требования 2.5 закрыты.

---
## Шаг 5. До/после по совету ИИ (15 мин)
1. Скриншот страницы 1 → `screenshots\before.png`.
2. Отправьте ChatGPT/Claude с вопросом: *«Review this Power BI page for a tour-operator client; give 5 concrete readability improvements.»*
3. Примените 1–3 совета → скриншот `screenshots\after.png` → запись 11 в журнале ИИ (что приняли, что нет и почему).
4. Скриншоты всех трёх страниц: `page1_overview.png`, `page2_drivers.png`, `page3_sentiment.png`.

---
## Шаг 6. Сохранение и экспорт (10 мин)
1. **Ctrl+S** — сохраняется `.pbip` (папка `report\`). В Git **не** должен попасть `cache.abf` (это уже в `.gitignore`).
2. **File → Save as → .pbix** → `Japan_Tourism.pbix` (для Moodle; вне папки репозитория или он игнорируется).
3. **File → Export → Export to PDF** → PDF отчёта для Moodle.

---
## Частые проблемы
| Проблема | Решение |
|---|---|
| Числа в 1000 раз больше/меньше, курс 1496 вместо 149.6 | Шаг 0: региональные настройки *English (United States)*, затем Refresh |
| `Arrivals YoY %` пустая | DimDate не отмечена как date table или связь Date не создана |
| Месяцы по алфавиту (Apr, Aug…) | `Month` → Sort by column → `MonthNo` |
| Стрелок drill-down нет | в оси X должно быть два поля (Year и Month) |
| Нет «Find anomalies» | ось X должна быть `Date` (не hierarchy), без Legend, обновите Power BI |
| Key Influencers: «not enough data» | убрать срезы, оставить фильтр `Vs2019 is not blank` |
| После переноса папки ничего не грузится | Transform data → Edit parameters → новый `ProjectFolder` → Refresh |
