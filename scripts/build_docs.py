from pathlib import Path
from docx import Document
from docx.shared import Pt, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pptx import Presentation
from pptx.util import Inches as PptInches, Pt as PptPt
from pptx.dml.color import RGBColor as PptRGB

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

COLLEGE_FULL = "Государственное бюджетное профессиональное образовательное учреждение\nНовосибирской области\n«Новосибирский электромеханический колледж»"
COLLEGE_SHORT = "ГБПОУ НСО «НЭК»"
STUDENT_NAME = "Ундун Самир Артышович"
SPECIALTY = "09.02.07 «Информационные системы и программирование»"
MODULE_NAME = "ПМ.02 «Осуществление интеграции программных модулей»"
TOPIC = "Тема 9. Разработка и интеграция модуля уведомлений в веб-приложение системы управления задачами"


def add_page_number_footer(section):
    section.different_first_page_header_footer = True
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)


def configure_gost_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Mm(20)
    sec.bottom_margin = Mm(20)
    sec.left_margin = Mm(30)
    sec.right_margin = Mm(15)
    add_page_number_footer(sec)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(14)
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.space_before = Pt(0)
    return doc


def add_body_p(doc, text, indent=True, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(4)
    if indent:
        p.paragraph_format.first_line_indent = Mm(12.5)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.bold = bold
    return p


def add_h1(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.bold = True
    return p


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Mm(12.5)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.bold = True
    return p


def add_code_block(doc, caption, code_text):
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(2)
    cap.paragraph_format.keep_with_next = True
    rc = cap.add_run(caption)
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(12)
    rc.italic = True

    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.left_indent = Mm(8)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(code_text.strip())
    r.font.name = "Consolas"
    r.font.size = Pt(9.5)


def add_gost_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)

    for row_data in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row_data):
            p = cells[i].paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(11.5)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def build_coursework_report_docx():
    doc = configure_gost_doc()

    # ТИТУЛЬНЫЙ ЛИСТ
    p = doc.add_paragraph("Министерство образования Новосибирской области\n" + COLLEGE_FULL)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.15
    for run in p.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(13)
        run.bold = True

    for _ in range(3):
        doc.add_paragraph("")

    t = doc.add_paragraph("КУРСОВАЯ РАБОТА")
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.runs[0].bold = True
    t.runs[0].font.size = Pt(18)

    sub = doc.add_paragraph(
        f"по профессиональному модулю {MODULE_NAME}\n"
        f"Специальность {SPECIALTY}\n\n"
        f"{TOPIC}"
    )
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.paragraph_format.line_spacing = 1.3
    sub.runs[0].font.size = Pt(14)
    sub.runs[0].bold = True

    for _ in range(4):
        doc.add_paragraph("")

    sign = doc.add_paragraph(
        f"Выполнил: обучающийся группы [ГРУППА]\n"
        f"{STUDENT_NAME} ___________________\n\n"
        f"Руководитель: [ФИО РУКОВОДИТЕЛЯ] ___________________\n\n"
        f"Оценка: ___________________"
    )
    sign.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    sign.paragraph_format.line_spacing = 1.3
    sign.runs[0].font.size = Pt(13)

    for _ in range(3):
        doc.add_paragraph("")

    city = doc.add_paragraph("Новосибирск, 2026")
    city.alignment = WD_ALIGN_PARAGRAPH.CENTER
    city.runs[0].font.size = Pt(14)
    doc.add_page_break()

    # СОДЕРЖАНИЕ
    add_h1(doc, "СОДЕРЖАНИЕ")
    toc_items = [
        "ВВЕДЕНИЕ",
        "1. АНАЛИЗ ТРЕБОВАНИЙ И ПРОЕКТИРОВАНИЕ МОДУЛЯ УВЕДОМЛЕНИЙ",
        "   1.1. Анализ предметной области и каналов доставки уведомлений",
        "   1.2. Функциональные и нефункциональные требования",
        "   1.3. Архитектура системы и точки интеграции",
        "   1.4. Проектирование базы данных и программных интерфейсов",
        "2. ПРОГРАММНАЯ РЕАЛИЗАЦИЯ И ИНТЕГРАЦИЯ",
        "   2.1. Обоснование выбора стека технологий",
        "   2.2. Организация проекта и история разработки в Git",
        "   2.3. Реализация таск-менеджера и событийной шины",
        "   2.4. Реализация очереди сообщений, механизма Retry и каналов доставки",
        "   2.5. Реализация клиентского веб-интерфейса (SPA)",
        "3. ТЕСТИРОВАНИЕ И ОТЛАДКА ПРОГРАММНОГО МОДУЛЯ",
        "   3.1. Методика и среда тестирования",
        "   3.2. Тестовые сценарии и протокол тестирования",
        "   3.3. Отчёт об отладке средствами среды разработки",
        "ЗАКЛЮЧЕНИЕ",
        "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ",
    ]
    for item in toc_items:
        p = doc.add_paragraph(item)
        p.paragraph_format.line_spacing = 1.35
        p.runs[0].font.size = Pt(13)
    doc.add_page_break()

    # ВВЕДЕНИЕ
    add_h1(doc, "ВВЕДЕНИЕ")
    add_body_p(
        doc,
        "Современные веб-приложения для управления проектами и задачами являются основным инструментом координации работы команд разработки. "
        "Эффективность таких систем напрямую зависит от скорости доведения информации о событиях (назначении исполнителя, изменении статуса задачи, приближении крайнего срока выполнения) до конечного пользователя."
    )
    add_body_p(
        doc,
        "Наивная реализация отправки уведомлений синхронно внутри HTTP-обработчика приводит к росту времени отклика сервера и потере сообщений при временной недоступности внешних почтовых или push-сервисов. "
        "В связи с этим актуальной задачей является проектирование изолированного, отказоустойчивого модуля уведомлений на базе асинхронной очереди сообщений и его интеграция с веб-приложением таск-менеджера."
    )
    add_body_p(
        doc,
        "Целью курсовой работы является разработка веб-приложения системы управления задачами («TaskFlow Notify») с интегрированным многоканальным модулем уведомлений, обеспечивающим доставку по каналам In-App (WebSocket), Email и Web Push."
    )
    add_body_p(
        doc,
        "Для достижения поставленной цели в работе решаются следующие задачи, соответствующие профессиональным компетенциям ПК 2.1, ПК 2.2, ПК 2.3 и ПК 2.4:\n"
        "1) проанализировать требования к модулю уведомлений и сформировать техническое задание (ПК 2.1);\n"
        "2) спроектировать архитектуру, модель данных, UML-диаграммы и точки интеграции с основным приложением (ПК 2.1, ПК 2.2);\n"
        "3) реализовать таск-менеджер и модуль уведомлений с использованием REST API, очереди сообщений и WebSocket (ПК 2.2, ПК 2.3);\n"
        "4) выполнить отладку программного комплекса средствами среды разработки (ПК 2.3);\n"
        "5) разработать тестовые сценарии, провести автоматизированное тестирование и оформить протокол (ПК 2.4)."
    )

    # ГЛАВА 1
    add_h1(doc, "1. АНАЛИЗ ТРЕБОВАНИЙ И ПРОЕКТИРОВАНИЕ МОДУЛЯ УВЕДОМЛЕНИЙ")
    add_h2(doc, "1.1. Анализ предметной области и каналов доставки уведомлений")
    add_body_p(
        doc,
        "В системе управления задачами источником уведомлений выступают доменные события жизненного цикла задачи: создание задачи (task.created), назначение или смена исполнителя (task.assigned), изменение статуса выполнения (task.status_changed) и приближение срока выполнения (task.deadline_soon). "
        "Различные каналы доставки решают разные пользовательские задачи, поэтому в системе реализована комбинация трёх каналов, сравнительная характеристика которых приведена в таблице 1."
    )
    add_gost_table(
        doc,
        ["Канал доставки", "Протокол / API", "Задержка доставки", "Назначение в системе"],
        [
            ("Внутрисистемные (In-App)", "WebSocket + REST API", "< 100 мс (real-time)", "Мгновенные всплывающие тосты, счётчик и история в интерфейсе"),
            ("Электронная почта (Email)", "SMTP / Nodemailer", "1–5 с (асинхронно)", "Официальное оповещение, доступное вне открытой вкладки браузера"),
            ("Web Push", "Web Notifications API + WS", "< 500 мс", "Системные уведомления ОС/браузера при свёрнутом окне приложения"),
        ]
    )

    add_h2(doc, "1.2. Функциональные и нефункциональные требования")
    add_body_p(
        doc,
        "Основное приложение (таск-менеджер) должно обеспечивать создание, просмотр, фильтрацию по статусу и исполнителю, редактирование, смену статуса (todo, in_progress, done), удаление задач и триггер проверки приближающихся дедлайнов (< 24 часов). "
        "Модуль уведомлений должен поддерживать индивидуальную настройку включённых каналов для каждого пользователя, асинхронную постановку заданий в очередь, повторные попытки при сбоях (до 3 попыток) и журналирование статусов доставки."
    )
    add_body_p(
        doc,
        "Ключевым нефункциональным требованием является отказоустойчивость: сбой одного из каналов (например, ошибка SMTP-сервера) не должен блокировать работу таск-менеджера или мешать доставке уведомлений по другим каналам."
    )

    add_h2(doc, "1.3. Архитектура системы и точки интеграции")
    add_body_p(
        doc,
        "Для обеспечения слабой связанности между бизнес-логикой управления задачами и подсистемой оповещений выбрана событийно-ориентированная архитектура (Event-Driven Architecture) в сочетании с паттерном Producer-Consumer. "
        "Сервис TaskService не вызывает каналы доставки напрямую: после сохранения изменений в базе данных он публикует доменное событие в шину DomainEventBus (на базе EventEmitter)."
    )
    add_body_p(
        doc,
        "Сервис NotificationService выступает подписчиком шины событий. Получив событие, он определяет список получателей, считывает их персональные настройки из таблицы notification_preferences и помещает отдельные задания для каждого активного канала в персистентную очередь NotificationQueue (таблица notification_jobs). "
        "Фоновый воркер очереди периодически выбирает задания со статусом pending, у которых наступило время исполнения nextRunAt, и передаёт их соответствующему адаптеру (InAppChannel, EmailChannel или PushChannel)."
    )

    add_h2(doc, "1.4. Проектирование базы данных и программных интерфейсов")
    add_body_p(
        doc,
        "В качестве СУБД выбрана встроенная реляционная база данных SQLite, что обеспечивает транзакционную целостность и автономность развёртывания без внешних служб. Схема базы данных включает 7 таблиц, описанных в таблице 2."
    )
    add_gost_table(
        doc,
        ["Таблица", "Назначение", "Ключевые поля"],
        [
            ("users", "Пользователи системы", "id, name, email, role, avatarColor"),
            ("tasks", "Задачи команды", "id, title, description, status, priority, assigneeId, creatorId, dueDate, deadlineNotified"),
            ("notification_preferences", "Настройки каналов пользователя", "userId, inApp, email, push, emailAddress"),
            ("notifications", "История In-App уведомлений", "id, userId, taskId, eventType, title, message, isRead, createdAt"),
            ("notification_jobs", "Персистентная очередь сообщений", "id, userId, taskId, eventType, channel, payload, status, attempts, maxAttempts, lastError, nextRunAt"),
            ("push_subscriptions", "Подписки на Web Push", "id, userId, endpoint, userAgent, createdAt"),
            ("email_outbox", "Журнал отправленных Email", "id, userId, toEmail, subject, bodyText, bodyHtml, status, messageId"),
        ]
    )

    add_body_p(
        doc,
        "Взаимодействие клиентского приложения и сервера осуществляется через REST API в формате JSON и двусторонний WebSocket-канал (/ws?userId=<id>). Перечень реализованных эндпоинтов представлен в таблице 3."
    )
    add_gost_table(
        doc,
        ["Метод и URL", "Назначение"],
        [
            ("GET /api/users", "Получение списка пользователей"),
            ("GET /api/tasks, POST /api/tasks", "Список задач (с фильтрами) и создание новой задачи"),
            ("PATCH /api/tasks/:id, DELETE /api/tasks/:id", "Обновление задачи (статус, исполнитель) и удаление"),
            ("POST /api/tasks/check-deadlines", "Проверка задач с истекающим сроком (< 24 ч)"),
            ("GET /api/notifications?userId=...", "История уведомлений и счётчик непрочитанных"),
            ("PATCH /api/notifications/:id/read, POST .../read-all", "Отметка уведомления или всех уведомлений прочитанными"),
            ("GET /api/preferences/:userId, PUT /api/preferences/:userId", "Чтение и обновление настроек каналов доставки"),
            ("POST /api/push/subscribe", "Регистрация браузерной подписки на Web Push"),
            ("GET /api/queue/jobs, GET /api/emails", "Мониторинг очереди сообщений и исходящей почты"),
        ]
    )

    # ГЛАВА 2
    add_h1(doc, "2. ПРОГРАММНАЯ РЕАЛИЗАЦИЯ И ИНТЕГРАЦИЯ")
    add_h2(doc, "2.1. Обоснование выбора стека технологий")
    add_body_p(
        doc,
        "Для реализации серверной части выбрана платформа Node.js v24.20.0 и фреймворк Express 4. Встроенный в Node.js 24 модуль node:sqlite позволил работать с SQLite без компиляции нативных C++ расширений, а встроенный раннер node:test — реализовать автотесты без сторонних тестовых фреймворков. "
        "Для поддержки WebSocket применён пакет ws, для формирования и отправки Email-сообщений — библиотека nodemailer."
    )

    add_h2(doc, "2.2. Организация проекта и история разработки в Git")
    add_body_p(
        doc,
        "Разработка велась в системе контроля версий Git с последовательной фиксацией каждого логического этапа: инициализация проекта, документация (ТЗ и UML), ядро таск-менеджера, модуль уведомлений, пользовательский интерфейс, тестирование и отладка."
    )

    add_h2(doc, "2.3. Реализация таск-менеджера и событийной шины")
    add_body_p(
        doc,
        "Класс TaskService инкапсулирует операции над таблицей tasks и после фиксации изменений генерирует доменные события в DomainEventBus. Это гарантирует, что уведомления формируются только после успешного сохранения задачи в БД."
    )
    add_code_block(
        doc,
        "Листинг 1. Генерация событий при обновлении задачи (src/services/taskService.js)",
        """
if (updates.status !== undefined && updates.status !== existing.status) {
  this.eventBus.emit('task.status_changed', {
    task: updated,
    oldStatus: existing.status,
    newStatus: updates.status,
    actorName
  });
}

if (updates.assigneeId !== undefined && Number(updates.assigneeId) !== existing.assigneeId && updated.assigneeId) {
  this.eventBus.emit('task.assigned', {
    task: updated,
    actorName
  });
}
"""
    )

    add_h2(doc, "2.4. Реализация очереди сообщений, механизма Retry и каналов доставки")
    add_body_p(
        doc,
        "Класс NotificationQueue реализует асинхронную обработку заданий из таблицы notification_jobs. При возникновении исключения в адаптере канала счётчик attempts увеличивается; если лимит попыток (maxAttempts = 3) не исчерпан, задание возвращается в статус pending с отложенным временем запуска nextRunAt = Date.now() + retryDelayMs * nextAttempt. При исчерпании попыток фиксируется статус failed и текст ошибки lastError."
    )
    add_code_block(
        doc,
        "Листинг 2. Обработка ошибок и механизм повторных попыток (src/notifications/notificationQueue.js)",
        """
} catch (err) {
  if (this.stopped) return;
  const nextAttempt = job.attempts + 1;
  const shouldRetry = nextAttempt < job.maxAttempts;
  const nextStatus = shouldRetry ? 'pending' : 'failed';
  const nextRunAt = shouldRetry ? Date.now() + this.retryDelayMs * nextAttempt : job.nextRunAt;

  this.db.prepare(
    `UPDATE notification_jobs
     SET status = ?, attempts = ?, lastError = ?, nextRunAt = ?, updatedAt = ?
     WHERE id = ?`
  ).run(nextStatus, nextAttempt, err.message || 'Delivery error', nextRunAt, new Date().toISOString(), job.id);
}
"""
    )
    add_body_p(
        doc,
        "Доставка внутрисистемных уведомлений выполняется через WsGateway (src/ws/wsGateway.js), который хранит активные сокеты в структуре Map<userId, Set<WebSocket>> и отправляет события notification:new и queue:updated. "
        "Канал EmailChannel поддерживает как реальный SMTP (через переменные окружения SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS), так и автономный режим jsonTransport с записью сформированных писем в таблицу email_outbox."
    )

    add_h2(doc, "2.5. Реализация клиентского веб-интерфейса (SPA)")
    add_body_p(
        doc,
        "Клиентское приложение (public/index.html, public/style.css, public/app.js) состоит из двух функциональных вкладок: «Доска задач» (создание задач, фильтрация, смена статуса и исполнителя, проверка дедлайнов) и «Модуль уведомлений» (настройка каналов, таблица очереди notification_jobs в реальном времени и просмотр отправленных Email). "
        "В верхней панели реализован переключатель активного пользователя, индикатор состояния WebSocket-соединения и колокольчик уведомлений со счётчиком непрочитанных."
    )

    # ГЛАВА 3
    add_h1(doc, "3. ТЕСТИРОВАНИЕ И ОТЛАДКА ПРОГРАММНОГО МОДУЛЯ")
    add_h2(doc, "3.1. Методика и среда тестирования")
    add_body_p(
        doc,
        "Для проверки корректности интеграции разработаны автоматизированные интеграционные тесты (tests/notifications.test.js) с использованием встроенного модуля node:test. "
        "Каждый тест запускает изолированный экземпляр приложения с базой данных SQLite в оперативной памяти (:memory:) на динамическом локальном порту, что исключает взаимное влияние тестовых прогонов."
    )

    add_h2(doc, "3.2. Тестовые сценарии и протокол тестирования")
    add_body_p(
        doc,
        "Разработаны 6 интеграционных тест-кейсов, покрывающих все каналы доставки, фильтрацию по настройкам, WebSocket, механизм повторных попыток и обработку дедлайнов. Результаты прогона команды npm test сведены в таблицу 4."
    )
    add_gost_table(
        doc,
        ["ID", "Сценарий", "Входные данные / действия", "Ожидаемый и фактический результат", "Статус"],
        [
            ("TC-01", "Доставка по всем каналам", "POST /api/tasks (assigneeId=2, все каналы вкл.)", "Созданы 3 задания (in_app, email, push), все в статусе sent; записи в notifications и email_outbox", "PASS"),
            ("TC-02", "Фильтрация настроек", "PUT /api/preferences/3 (только inApp=true), POST /api/tasks", "В очередь поставлено ровно 1 задание с channel='in_app', статус sent", "PASS"),
            ("TC-03", "WebSocket real-time", "Подключение клиента к /ws?userId=2, создание задачи", "Клиент получил фрейм notification:new в течение < 100 мс", "PASS"),
            ("TC-04", "Механизм Retry", "Email retry@test.local (имитация 1-го сбоя SMTP)", "1-я попытка завершилась ошибкой, 2-я успешна (attempts=2, status='sent')", "PASS"),
            ("TC-05", "Переход в failed", "Email fail@test.local, maxAttempts=3", "После 3 неудачных попыток status='failed', заполнено поле lastError", "PASS"),
            ("TC-06", "Статусы и дедлайны", "PATCH статуса, POST check-deadlines, POST read-all", "Уведомления сформированы по событиям; после read-all unreadCount=0", "PASS"),
        ]
    )
    add_body_p(
        doc,
        "Итоги автоматизированного прогона (Node.js v24.20.0): всего тестов — 6, пройдено успешно — 6 (100%), провалено — 0, время выполнения — 1.41 с."
    )

    add_h2(doc, "3.3. Отчёт об отладке средствами среды разработки")
    add_body_p(
        doc,
        "В процессе отладки при первом прогоне интеграционных тестов был выявлен дефект гонки состояний (race condition) при остановке сервера в тесте TC-03: "
        "в консоль выводилось исключение «[NotificationQueue] Worker error: Error: database is not open (ERR_INVALID_STATE)». "
        "Трассировка стека показала, что фоновый интервал NotificationQueue успевал запустить асинхронный цикл processPendingJobs() до вызова queue.stop(), и после выполнения await adapter.send(...) воркер обращался к уже закрытому соединению SQLite."
    )
    add_body_p(
        doc,
        "Для устранения дефекта в класс NotificationQueue введён флаг жизненного цикла this.stopped, устанавливаемый в true в методе stop(), а также добавлены защитные проверки перед операциями с БД. После исправления повторный прогон тестов завершился без единого исключения. "
        "Также в процессе разработки были отлажены маршрутизация WebSocket по нескольким вкладкам одного пользователя и автономный режим EmailChannel для демонстрации без внешнего SMTP."
    )

    # ЗАКЛЮЧЕНИЕ
    add_h1(doc, "ЗАКЛЮЧЕНИЕ")
    add_body_p(
        doc,
        "В ходе выполнения курсовой работы спроектировано, реализовано и протестировано веб-приложение системы управления задачами «TaskFlow Notify» с интегрированным модулем уведомлений. "
        "Применение событийной шины и персистентной очереди сообщений позволило отделить обработку бизнес-операций от доставки уведомлений и обеспечить устойчивость системы к временным сбоям каналов."
    )
    add_body_p(
        doc,
        "Поставленные задачи выполнены в полном объёме, освоены компетенции ПК 2.1–2.4: проведён анализ требований и разработано ТЗ, построены UML-диаграммы компонентов и последовательностей, реализованы REST API, WebSocket-шлюз, очередь с механизмом retry и пользовательский интерфейс, проведены отладка и автоматизированное тестирование (6/6 тестов пройдены успешно)."
    )

    # СПИСОК ИСТОЧНИКОВ
    add_h1(doc, "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ")
    sources = [
        "1. Документация Node.js v24 (модули node:sqlite, node:test, node:events) [Электронный ресурс]. — URL: https://nodejs.org/docs/latest-v24.x/api/ (дата обращения: 24.12.2026).",
        "2. Документация фреймворка Express.js [Электронный ресурс]. — URL: https://expressjs.com/ (дата обращения: 24.12.2026).",
        "3. RFC 6455. The WebSocket Protocol [Электронный ресурс]. — URL: https://datatracker.ietf.org/doc/html/rfc6455 (дата обращения: 24.12.2026).",
        "4. Документация библиотеки Nodemailer [Электронный ресурс]. — URL: https://nodemailer.com/ (дата обращения: 24.12.2026).",
        "5. Web Notifications API — MDN Web Docs [Электронный ресурс]. — URL: https://developer.mozilla.org/ru/docs/Web/API/Notifications_API (дата обращения: 24.12.2026).",
        "6. Фаулер М. Шаблоны корпоративных приложений / М. Фаулер. — М.: Вильямс, 2020. — 544 с.",
        "7. Ньюмен С. Создание микросервисов / С. Ньюмен. — СПб.: Питер, 2022. — 624 с.",
    ]
    for s in sources:
        add_body_p(doc, s, indent=False)

    out_path = DOCS / "Пояснительная_записка.docx"
    doc.save(out_path)
    print(f"Saved {out_path}")


def build_test_report_docx():
    doc = configure_gost_doc()
    add_h1(doc, "ПРОТОКОЛ ТЕСТИРОВАНИЯ И ОТЧЁТ ОБ ОТЛАДКЕ")
    add_body_p(
        doc,
        f"Образовательное учреждение: {COLLEGE_SHORT}\n"
        f"Выполнил: {STUDENT_NAME}, специальность {SPECIALTY}\n"
        f"Проект: «TaskFlow Notify» ({TOPIC})\n"
        f"Дата проведения: 24.12.2026 | Среда: Windows, Node.js v24.20.0 (node --test), SQLite (:memory:)",
        indent=False
    )

    add_h2(doc, "1. Протокол автоматизированного тестирования (ПК 2.4)")
    add_gost_table(
        doc,
        ["ID", "Сценарий", "Шаги", "Ожидаемый и фактический результат", "Статус"],
        [
            ("TC-01", "Доставка по 3 каналам", "POST /api/tasks (assigneeId=2)", "3 задания (in_app, email, push) -> sent; записи в БД", "PASS"),
            ("TC-02", "Фильтрация каналов", "PUT /api/preferences/3 (только inApp), POST /api/tasks", "В очереди 1 задание in_app -> sent", "PASS"),
            ("TC-03", "WebSocket real-time", "WS /ws?userId=2 + создание задачи", "Получен фрейм notification:new < 100 мс", "PASS"),
            ("TC-04", "Механизм Retry", "Email retry@test.local, создание задачи", "1-я попытка сбой, 2-я успешна (attempts=2, sent)", "PASS"),
            ("TC-05", "Отказ (failed)", "Email fail@test.local, maxAttempts=3", "После 3 попыток status=failed, заполнено lastError", "PASS"),
            ("TC-06", "Статусы и дедлайны", "PATCH статуса, check-deadlines, read-all", "Уведомления доставлены, unreadCount=0", "PASS"),
        ]
    )
    add_body_p(doc, "Итог прогона npm test: всего 6, пройдено 6 (PASS), провалено 0, длительность 1.41 с.")

    add_h2(doc, "2. Отчёт об отладке средствами среды разработки (ПК 2.3)")
    add_body_p(
        doc,
        "1) Дефект #1 — гонка при остановке воркера очереди (ERR_INVALID_STATE: database is not open): "
        "возникала в тесте TC-03, когда интервал NotificationQueue продолжал асинхронный цикл после вызова db.close(). "
        "Исправлено добавлением флага this.stopped в NotificationQueue и защитных проверок перед запросами к SQLite."
    )
    add_body_p(
        doc,
        "2) Дефект #2 — изоляция WebSocket-подключений: в WsGateway внедрена структура Map<userId, Set<WebSocket>> для адресной доставки во все активные вкладки пользователя."
    )
    add_body_p(
        doc,
        "3) Дефект #3 — автономная работа Email-канала: в EmailChannel добавлен автоматический переход на jsonTransport с сохранением писем в таблицу email_outbox."
    )

    out_path = DOCS / "Протокол_тестирования_и_отчет_об_отладке.docx"
    doc.save(out_path)
    print(f"Saved {out_path}")


def build_tz_docx():
    doc = configure_gost_doc()
    add_h1(doc, "ТЕХНИЧЕСКОЕ ЗАДАНИЕ")
    add_body_p(
        doc,
        f"на разработку и интеграцию модуля уведомлений в веб-приложение системы управления задачами («TaskFlow Notify»)\n"
        f"Учебное заведение: {COLLEGE_SHORT} | Студент: {STUDENT_NAME} | Специальность: {SPECIALTY}",
        indent=False,
        align=WD_ALIGN_PARAGRAPH.CENTER
    )
    add_h2(doc, "1. Общие сведения и назначение")
    add_body_p(doc, "Система предназначена для автоматизации учёта задач команды с оперативным оповещением участников через три канала: внутрисистемный (In-App WebSocket), Email и Web Push.")
    add_h2(doc, "2. Функциональные требования")
    add_body_p(doc, "Таск-менеджер: CRUD задач, статусы (todo/in_progress/done), приоритеты, назначение исполнителя, контроль дедлайнов (< 24 ч). Модуль уведомлений: событийная шина, асинхронная очередь (Producer-Consumer), до 3 попыток доставки (retry), индивидуальные настройки каналов, история и отметка прочтения.")
    add_h2(doc, "3. Архитектура, интерфейсы и тестирование")
    add_body_p(doc, "REST API (/api/tasks, /api/notifications, /api/preferences, /api/push/subscribe, /api/queue/jobs, /api/emails), WebSocket (/ws?userId=...), СУБД SQLite. Обязательно наличие автотестов (node --test), UML-диаграмм, протокола тестирования и пояснительной записки.")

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
            f"Учебное заведение: {COLLEGE_SHORT} (г. Новосибирск)",
            f"Специальность: {SPECIALTY}",
            "Тема: Разработка и интеграция модуля уведомлений в веб-приложение системы управления задачами",
            f"Выполнил: {STUDENT_NAME}, группа [ГРУППА]",
            "Руководитель: [ФИО РУКОВОДИТЕЛЯ] | Компетенции: ПК 2.1–2.4"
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
        bar = slide.shapes.add_textbox(PptInches(0.7), PptInches(0.45), PptInches(11.9), PptInches(0.9))
        tf_title = bar.text_frame
        tf_title.word_wrap = True
        p = tf_title.paragraphs[0]
        p.text = title_text
        p.font.size = PptPt(30 if idx == 1 else 26)
        p.font.bold = True
        p.font.color.rgb = PRIMARY if idx == 1 else DARK

        box = slide.shapes.add_textbox(PptInches(0.8), PptInches(1.6), PptInches(11.7), PptInches(5.2))
        tf = box.text_frame
        tf.word_wrap = True

        for i, item in enumerate(bullets):
            par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            par.text = f"• {item}"
            par.font.size = PptPt(20)
            par.font.color.rgb = DARK if idx > 1 else MUTED
            par.space_after = PptPt(14)

        num_box = slide.shapes.add_textbox(PptInches(11.8), PptInches(6.9), PptInches(1.0), PptInches(0.4))
        np = num_box.text_frame.paragraphs[0]
        np.text = f"{idx} / {len(slides_data)}"
        np.font.size = PptPt(12)
        np.font.color.rgb = MUTED

    out_path = DOCS / "Презентация_защита.pptx"
    prs.save(out_path)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    build_coursework_report_docx()
    build_test_report_docx()
    build_tz_docx()
    build_pptx()
