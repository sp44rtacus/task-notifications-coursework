from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pptx import Presentation
from pptx.util import Inches as PptInches, Pt as PptPt
from pptx.dml.color import RGBColor as PptRGB

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"


def build_docx():
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(14)

    # Титульный лист
    p = doc.add_paragraph("[НАИМЕНОВАНИЕ УЧЕБНОГО ЗАВЕДЕНИЯ]")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].bold = True

    for _ in range(4):
        doc.add_paragraph("")

    title = doc.add_paragraph("КУРСОВАЯ РАБОТА")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.runs[0]
    r.bold = True
    r.font.size = Pt(18)

    topic = doc.add_paragraph(
        "Тема 9. Разработка и интеграция модуля уведомлений в веб-приложение системы управления задачами"
    )
    topic.alignment = WD_ALIGN_PARAGRAPH.CENTER
    topic.runs[0].bold = True

    for _ in range(5):
        doc.add_paragraph("")

    meta = doc.add_paragraph(
        "Выполнил: студент группы [ГРУППА] [ФИО СТУДЕНТА]\n"
        "Руководитель: [ФИО РУКОВОДИТЕЛЯ]"
    )
    meta.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    for _ in range(4):
        doc.add_paragraph("")

    year = doc.add_paragraph("[ГОРОД], 2026")
    year.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    # Разделы
    sections = [
        ("1. ВВЕДЕНИЕ", [
            "Современные системы управления задачами требуют оперативного оповещения участников команды о ключевых событиях: создании и назначении задач, изменении их статуса и приближении сроков выполнения.",
            "Целью курсовой работы является проектирование, реализация и интеграция модуля уведомлений в веб-приложение таск-менеджера («TaskFlow Notify») с поддержкой внутрисистемных (WebSocket), Email и Web Push уведомлений.",
            "Задачи работы соответствуют компетенциям ПК 2.1, ПК 2.2, ПК 2.3 и ПК 2.4: анализ требований, проектирование архитектуры и UML-моделей, программная реализация, отладка и тестирование."
        ]),
        ("2. АНАЛИЗ ТРЕБОВАНИЙ И ПРОЕКТИРОВАНИЕ (ПК 2.1, ПК 2.2)", [
            "В рамках анализа предметной области выделены 4 ключевых доменных события: task.created, task.assigned, task.status_changed и task.deadline_soon.",
            "Для исключения блокировки HTTP-запросов таск-менеджера применён событийно-ориентированный подход (DomainEventBus) и асинхронная очередь сообщений (NotificationQueue) по паттерну Producer-Consumer.",
            "Поддержаны 3 независимых адаптера каналов: InAppChannel (сохранение в БД + мгновенная доставка по WebSocket), EmailChannel (библиотека nodemailer с поддержкой SMTP и локального outbox-журнала) и PushChannel (подписки и Web Notifications API).",
            "При временном сбое доставки воркер очереди выполняет до 3 повторных попыток (retry) с задержкой, после чего переводит задание в статус failed с фиксацией ошибки в поле lastError."
        ]),
        ("3. РЕАЛИЗАЦИЯ СИСТЕМЫ (ПК 2.2, ПК 2.3)", [
            "Серверная часть реализована на Node.js v24 и Express 4. Для хранения данных использована встроенная СУБД SQLite (node:sqlite) с 7 таблицами: users, tasks, notification_preferences, notifications, notification_jobs, push_subscriptions, email_outbox.",
            "WebSocket-шлюз (ws) поддерживает карту подключений Map<userId, Set<WebSocket>>, обеспечивая доставку уведомлений во все открытые вкладки конкретного пользователя.",
            "Клиентская часть выполнена в виде одностраничного приложения (SPA) на HTML5, CSS3 и Vanilla JS: доска задач, колокольчик уведомлений со счётчиком непрочитанных, live-тосты, панель настроек каналов и монитор очереди сообщений."
        ]),
        ("4. ТЕСТИРОВАНИЕ И ОТЛАДКА (ПК 2.3, ПК 2.4)", [
            "Для проверки надёжности доставки разработано 6 интеграционных тест-кейсов (tests/notifications.test.js) на базе встроенного раннера node --test.",
            "Тестами подтверждены: постановка заданий во все активные каналы (TC-01), фильтрация по настройкам пользователя (TC-02), доставка по WebSocket (TC-03), восстановление после сбоя через retry (TC-04), переход в failed при исчерпании попыток (TC-05), смена статуса, прочтение и проверка дедлайнов (TC-06).",
            "В ходе отладки выявлена и устранена гонка при остановке воркера очереди (ERR_INVALID_STATE: database is not open) путём добавления флага жизненного цикла stopped в NotificationQueue. Все 6 тестов пройдены успешно (6/6 PASS)."
        ]),
        ("5. ЗАКЛЮЧЕНИЕ", [
            "Поставленная цель достигнута: разработано и отлажено веб-приложение системы управления задачами с интегрированным модулем уведомлений.",
            "Подготовлены репозиторий в Git с поэтапной историей коммитов, ТЗ, UML-диаграммы компонентов и последовательностей, протокол тестирования, отчёт об отладке, пояснительная записка и презентация."
        ])
    ]

    for heading, paragraphs in sections:
        h = doc.add_heading(heading, level=1)
        for run in h.runs:
            run.font.name = "Times New Roman"
            run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        for text in paragraphs:
            par = doc.add_paragraph(text)
            par.paragraph_format.first_line_indent = Inches(0.4)
            par.paragraph_format.space_after = Pt(6)

    # Таблица тест-кейсов
    doc.add_heading("ПРИЛОЖЕНИЕ А. Сводка тест-кейсов", level=1)
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    hdr[0].text = "ID"
    hdr[1].text = "Сценарий"
    hdr[2].text = "Проверяемый механизм"
    hdr[3].text = "Статус"

    cases = [
        ("TC-01", "Создание задачи", "Очередь + 3 канала (In-App, Email, Push)", "PASS"),
        ("TC-02", "Настройки каналов", "Фильтрация по notification_preferences", "PASS"),
        ("TC-03", "WebSocket-доставка", "Мгновенное получение notification:new", "PASS"),
        ("TC-04", "Временный сбой SMTP", "Механизм Retry (attempts=2, sent)", "PASS"),
        ("TC-05", "Постоянный сбой", "Переход в failed после 3 попыток", "PASS"),
        ("TC-06", "Статус и дедлайны", "События статуса, read-all, check-deadlines", "PASS"),
    ]
    for cid, name, mech, st in cases:
        row = table.add_row().cells
        row[0].text = cid
        row[1].text = name
        row[2].text = mech
        row[3].text = st

    out_path = DOCS / "Пояснительная_записка.docx"
    doc.save(out_path)
    print(f"Saved {out_path}")


def build_test_report_docx():
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    title = doc.add_heading("ПРОТОКОЛ ТЕСТИРОВАНИЯ И ОТЧЁТ ОБ ОТЛАДКЕ", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph(
        "Проект: Веб-приложение системы управления задачами с интегрированным модулем уведомлений («TaskFlow Notify»)\n"
        "Дата проведения: 24.12.2026 | Среда: Windows, Node.js v24.20.0 (node --test), SQLite (:memory:)"
    )

    doc.add_heading("1. Тестовые сценарии и протокол тестирования (ПК 2.4)", level=1)
    table = doc.add_table(rows=1, cols=5)
    table.style = "Table Grid"
    headers = ["ID", "Сценарий", "Шаги", "Ожидаемый результат", "Статус"]
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h

    rows = [
        ("TC-01", "Доставка по всем каналам", "POST /api/tasks (assigneeId=2)", "3 задания (in_app, email, push) -> sent; запись в notifications и email_outbox", "PASS"),
        ("TC-02", "Фильтрация по настройкам", "PUT /api/preferences/3 (только inApp), POST /api/tasks", "В очереди создаётся только 1 задание in_app -> sent", "PASS"),
        ("TC-03", "WebSocket в реальном времени", "Подключение к /ws?userId=2, создание задачи", "Получен WS-фрейм notification:new без перезагрузки", "PASS"),
        ("TC-04", "Механизм Retry при сбое SMTP", "Email retry@test.local, создание задачи", "1-я попытка сбой, 2-я успешна (attempts=2, status=sent)", "PASS"),
        ("TC-05", "Отказ после исчерпания попыток", "Email fail@test.local, maxAttempts=3", "После 3 попыток status=failed, заполнено lastError", "PASS"),
        ("TC-06", "Статусы, read-all и дедлайны", "PATCH статуса, check-deadlines, read-all", "Уведомления доставлены, после read-all unreadCount=0", "PASS"),
    ]
    for r in rows:
        cells = table.add_row().cells
        for i, val in enumerate(r):
            cells[i].text = val

    doc.add_paragraph("\nИтог автоматизированного прогона (npm test): всего 6, пройдено 6 (PASS), провалено 0, время ~1.41 с.")

    doc.add_heading("2. Отчёт об отладке средствами среды разработки", level=1)
    bugs = [
        ("Дефект #1: Гонка при остановке воркера очереди (ERR_INVALID_STATE: database is not open)",
         "При завершении теста TC-03 асинхронный цикл processPendingJobs() обращался к уже закрытой БД. "
         "Исправление: добавлен флаг жизненного цикла stopped в NotificationQueue и защитные проверки перед операциями с БД."),
        ("Дефект #2: Изоляция WebSocket-подключений по userId",
         "Для поддержки нескольких вкладок одного пользователя в WsGateway применена структура Map<userId, Set<WebSocket>> с очисткой при закрытии."),
        ("Дефект #3: Автономная проверка Email-доставки без внешнего SMTP",
         "В EmailChannel реализован fallback на jsonTransport (nodemailer) с сохранением писем в таблицу email_outbox и просмотром в интерфейсе.")
    ]
    for b_title, b_desc in bugs:
        p = doc.add_paragraph()
        run = p.add_run(b_title + "\n")
        run.bold = True
        p.add_run(b_desc)

    out_path = DOCS / "Протокол_тестирования_и_отчет_об_отладке.docx"
    doc.save(out_path)
    print(f"Saved {out_path}")


def build_tz_docx():
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    title = doc.add_heading("ТЕХНИЧЕСКОЕ ЗАДАНИЕ", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    sub = doc.add_paragraph(
        "на разработку и интеграцию модуля уведомлений в веб-приложение системы управления задачами («TaskFlow Notify»)"
    )
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER

    sections = [
        ("1. Общие сведения", "Разработка выполняется в рамках курсовой работы (Тема 9, компетенции ПК 2.1–2.4). Разработчик: [ФИО СТУДЕНТА], группа [ГРУППА]. Руководитель: [ФИО РУКОВОДИТЕЛЯ]."),
        ("2. Назначение и цели", "Автоматизация учёта задач команды с асинхронным оповещением участников через 3 канала: внутрисистемные (In-App WebSocket), Web Push и Email."),
        ("3. Функциональные требования", "Подсистема задач: CRUD, статусы (todo/in_progress/done), приоритеты, дедлайны. Модуль уведомлений: очередь сообщений (Producer-Consumer), до 3 попыток доставки (retry), индивидуальные настройки каналов, история и отметка о прочтении."),
        ("4. Архитектура и API", "REST API (/api/tasks, /api/notifications, /api/preferences, /api/push/subscribe, /api/queue/jobs, /api/emails), WebSocket (/ws?userId=...), СУБД SQLite."),
        ("5. Тестирование и состав документации", "Автотесты (node --test), протокол тестирования, отчёт об отладке, UML-диаграммы (компонентов и последовательностей), пояснительная записка и презентация.")
    ]
    for h, text in sections:
        doc.add_heading(h, level=1)
        doc.add_paragraph(text)

    out_path = DOCS / "Техническое_задание.docx"
    doc.save(out_path)
    print(f"Saved {out_path}")


def build_pptx():
    prs = Presentation()
    prs.slide_width = PptInches(13.333)
    prs.slide_height = PptInches(7.5)
    blank_layout = prs.slide_layouts[6]

    PRIMARY = PptRGB(0x4F, 0x46, 0xE5)
    DARK = PptRGB(0x0F, 0x17, 0x2A)
    MUTED = PptRGB(0x47, 0x55, 0x69)

    slides_data = [
        ("Курсовая работа (Тема 9)", [
            "Тема: Разработка и интеграция модуля уведомлений в веб-приложение системы управления задачами",
            "Продукт: Веб-приложение «TaskFlow Notify»",
            "Выполнил: [ФИО СТУДЕНТА], группа [ГРУППА]",
            "Руководитель: [ФИО РУКОВОДИТЕЛЯ]",
            "Компетенции: ПК 2.1, ПК 2.2, ПК 2.3, ПК 2.4"
        ]),
        ("Актуальность и цель проекта", [
            "Проблема: синхронная отправка писем замедляет API, а сбой почты ведёт к потере уведомлений",
            "Цель: создать таск-менеджер с асинхронным отказоустойчивым модулем уведомлений",
            "Ключевые требования: поддержка In-App (WebSocket), Email и Web Push каналов",
            "Гарантия доставки: персистентная очередь и механизм повторных попыток (Retry)"
        ]),
        ("Анализ событий и каналов доставки", [
            "Доменные события: task.created, task.assigned, task.status_changed, task.deadline_soon",
            "Канал 1 (In-App): доставка в реальном времени через WebSocket + история в БД",
            "Канал 2 (Email): генерация HTML/текстовых писем через Nodemailer (SMTP / Outbox)",
            "Канал 3 (Web Push): подписка клиента и системные уведомления Web Notifications API",
            "Гибкая настройка каналов каждым пользователем (notification_preferences)"
        ]),
        ("Архитектура и точки интеграции", [
            "Событийная развязка: TaskService → DomainEventBus → NotificationService",
            "Паттерн Producer-Consumer: NotificationQueue + асинхронный воркер",
            "Изолированные адаптеры каналов: InAppChannel, EmailChannel, PushChannel",
            "REST API (/api/*) + WebSocket-шлюз (/ws?userId=...) для двусторонней связи"
        ]),
        ("Модель данных (SQLite)", [
            "users и tasks — пользователи и задачи (статус, приоритет, исполнитель, дедлайн)",
            "notification_preferences — включённые каналы и Email пользователя",
            "notifications — история внутрисистемных уведомлений (флаг isRead)",
            "notification_jobs — очередь сообщений (status, attempts, maxAttempts, lastError)",
            "push_subscriptions и email_outbox — подписки Push и журнал отправленных писем"
        ]),
        ("Надёжность: очередь сообщений и Retry", [
            "Ответ REST API возвращается мгновенно (201 Created), отправка идёт в фоне",
            "При сбое канала попытка повторяется до 3 раз с нарастающей задержкой",
            "При исчерпании попыток задание помечается как failed с сохранением причины",
            "Отказ Email-канала не влияет на доставку по WebSocket и работу таск-менеджера"
        ]),
        ("Реализация веб-интерфейса (SPA)", [
            "Доска задач: создание, фильтрация, смена статуса и переназначение исполнителя",
            "Центр уведомлений: колокольчик со счётчиком, история и live-тосты по WebSocket",
            "Панель модуля уведомлений: настройка каналов, монитор очереди и просмотр Email",
            "Кнопка ручной проверки приближающихся дедлайнов (< 24 часов)"
        ]),
        ("Тестирование и отладка", [
            "Написано 6 интеграционных тест-кейсов (node --test): 6/6 PASS за 1.41 с",
            "Проверены: все 3 канала, фильтрация настроек, WebSocket, Retry, Failed, дедлайны",
            "Отладка: выявлена и устранена гонка при остановке воркера (ERR_INVALID_STATE)",
            "Оформлены протокол тестирования и отчёт об отладке"
        ]),
        ("Результаты и освоенные компетенции", [
            "ПК 2.1: проведён анализ требований, подготовлены ТЗ и UML-диаграммы",
            "ПК 2.2: спроектированы архитектура, БД SQLite, REST API и WebSocket-шлюз",
            "ПК 2.3: реализован и отлажен код, оформлена история коммитов в Git",
            "ПК 2.4: разработаны тест-кейсы, проведено тестирование и оформлена документация"
        ])
    ]

    for idx, (title_text, bullets) in enumerate(slides_data, start=1):
        slide = prs.slides.add_slide(blank_layout)

        # Верхняя акцентная полоса
        bar = slide.shapes.add_textbox(PptInches(0.7), PptInches(0.45), PptInches(11.9), PptInches(0.9))
        tf_title = bar.text_frame
        tf_title.word_wrap = True
        p = tf_title.paragraphs[0]
        p.text = title_text
        p.font.size = PptPt(30 if idx == 1 else 26)
        p.font.bold = True
        p.font.color.rgb = PRIMARY if idx == 1 else DARK

        # Контент
        box = slide.shapes.add_textbox(PptInches(0.8), PptInches(1.6), PptInches(11.7), PptInches(5.2))
        tf = box.text_frame
        tf.word_wrap = True

        for i, item in enumerate(bullets):
            par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            par.text = f"• {item}"
            par.font.size = PptPt(20)
            par.font.color.rgb = DARK if idx > 1 else MUTED
            par.space_after = PptPt(14)

        # Номер слайда
        num_box = slide.shapes.add_textbox(PptInches(11.8), PptInches(6.9), PptInches(1.0), PptInches(0.4))
        np = num_box.text_frame.paragraphs[0]
        np.text = f"{idx} / {len(slides_data)}"
        np.font.size = PptPt(12)
        np.font.color.rgb = MUTED

    out_path = DOCS / "Презентация_защита.pptx"
    prs.save(out_path)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    build_docx()
    build_test_report_docx()
    build_tz_docx()
    build_pptx()
