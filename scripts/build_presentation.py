from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
IMG = DOCS / "images"

# Палитра
NAVY = RGBColor(0x0F, 0x17, 0x2A)
SLATE = RGBColor(0x1E, 0x29, 0x3B)
INDIGO = RGBColor(0x4F, 0x46, 0xE5)
INDIGO_LIGHT = RGBColor(0xEE, 0xF2, 0xFF)
CYAN = RGBColor(0x08, 0x91, 0xB2)
CYAN_LIGHT = RGBColor(0xEC, 0xFE, 0xFF)
GREEN = RGBColor(0x05, 0x96, 0x69)
GREEN_LIGHT = RGBColor(0xEC, 0xFD, 0xF5)
RED = RGBColor(0xDC, 0x26, 0x26)
RED_LIGHT = RGBColor(0xFE, 0xF2, 0xF2)
AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_LIGHT = RGBColor(0xFF, 0xFB, 0xEB)
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)


def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color, border_color=None, rounded=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(1.5)
    else:
        shp.line.fill.background()
    return shp


def add_text(slide, x, y, w, h, text, size=18, bold=False, color=NAVY, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    p.text = text
    p.font.name = "Segoe UI"
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    return box


def add_bullets(slide, x, y, w, h, items, size=16, color=SLATE, space=10):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"▸ {item}"
        p.font.name = "Segoe UI"
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.space_after = Pt(space)
    return box


def add_header(slide, title, subtitle, page_num, total=11):
    set_bg(slide, BG_LIGHT)
    # Верхняя акцентная полоска
    add_rect(slide, 0, 0, 13.333, 0.12, INDIGO, rounded=False)
    add_text(slide, 0.6, 0.3, 10.5, 0.55, title, size=26, bold=True, color=NAVY)
    add_text(slide, 0.6, 0.85, 11.5, 0.35, subtitle, size=14, color=MUTED)
    add_text(slide, 12.0, 0.35, 0.8, 0.4, f"{page_num}/{total}", size=13, bold=True, color=INDIGO, align=PP_ALIGN.RIGHT)


def add_img_card(slide, img_name, x, y, w, h):
    p = IMG / img_name
    add_rect(slide, x - 0.08, y - 0.08, w + 0.16, h + 0.16, WHITE, border_color=BORDER, rounded=True)
    if p.exists():
        slide.shapes.add_picture(str(p), Inches(x), Inches(y), width=Inches(w))


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ==================== СЛАЙД 1: ТИТУЛЬНЫЙ (ТЁМНЫЙ) ====================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY)
    add_rect(s1, 0, 0, 0.25, 7.5, INDIGO, rounded=False)
    add_rect(s1, 0.8, 0.7, 7.8, 0.45, SLATE, border_color=INDIGO)
    add_text(s1, 0.95, 0.76, 7.5, 0.35, "ГБПОУ НСО «Новосибирский электромеханический колледж» • 09.02.07", size=13, bold=True, color=RGBColor(0xA5, 0xB4, 0xFC))

    add_text(s1, 0.8, 1.6, 11.5, 1.0, "TaskFlow Notify", size=48, bold=True, color=WHITE)
    add_text(
        s1, 0.8, 2.65, 11.2, 1.3,
        "Разработка и интеграция модуля уведомлений\nв веб-приложение системы управления задачами",
        size=28, bold=False, color=RGBColor(0xE2, 0xE8, 0xF0)
    )

    # 3 бейджа технологий
    badges = [("Node.js + Express", 0.8), ("WebSocket + Queue", 3.4), ("Email + Web Push + SQLite", 6.2)]
    for txt, bx in badges:
        add_rect(s1, bx, 4.35, 2.4 if bx < 6 else 3.2, 0.48, INDIGO)
        add_text(s1, bx, 4.43, 2.4 if bx < 6 else 3.2, 0.35, txt, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    # Нижняя карточка автора
    add_rect(s1, 0.8, 5.4, 11.7, 1.4, SLATE, border_color=RGBColor(0x33, 0x41, 0x55))
    add_text(
        s1, 1.1, 5.58, 7.0, 1.1,
        "Выполнил: Ундун Самир Артышович, группа ИСП-431\n"
        "ПМ.02 Осуществление интеграции программных модулей (ПК 2.1–2.4)",
        size=16, color=WHITE
    )
    add_text(
        s1, 8.5, 5.58, 3.7, 1.1,
        "Тема 9 • Курсовая работа\nг. Новосибирск, 2026 г.",
        size=16, color=RGBColor(0x94, 0xA3, 0xB8), align=PP_ALIGN.RIGHT
    )

    # ==================== СЛАЙД 2: ПРОБЛЕМА -> РЕШЕНИЕ ====================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Зачем нужен отдельный модуль уведомлений?", "Проблема синхронной рассылки и наше архитектурное решение", 2)

    add_rect(s2, 0.6, 1.5, 5.8, 5.2, RED_LIGHT, border_color=RED)
    add_text(s2, 0.9, 1.75, 5.2, 0.5, "Обычный подход (Проблемы)", size=22, bold=True, color=RED)
    add_bullets(s2, 0.9, 2.4, 5.2, 4.0, [
        "Отправка Email прямо внутри HTTP-запроса тормозит интерфейс на 2–5 секунд",
        "Временный сбой SMTP приводит к безвозвратной потере уведомления",
        "Пользователь не узнаёт о новой задаче без ручного обновления страницы (F5)",
        "Жёсткая связность кода: нельзя легко добавить новый канал (Push, Telegram)"
    ], size=17, space=16)

    add_rect(s2, 6.9, 1.5, 5.8, 5.2, GREEN_LIGHT, border_color=GREEN)
    add_text(s2, 7.2, 1.75, 5.2, 0.5, "Решение в TaskFlow Notify", size=22, bold=True, color=GREEN)
    add_bullets(s2, 7.2, 2.4, 5.2, 4.0, [
        "Развязка через DomainEventBus — API отвечает мгновенно (201 Created)",
        "Персистентная очередь (notification_jobs) с фоновым воркером",
        "Механизм Retry: до 3 попыток с нарастающей задержкой при сбоях",
        "Доставка в реальном времени по WebSocket + единый интерфейс адаптеров"
    ], size=17, space=16)

    # ==================== СЛАЙД 3: 3 КАНАЛА ДОСТАВКИ ====================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Многоканальная доставка и фильтрация событий", "Гибкая настройка под каждого пользователя", 3)

    cards = [
        ("1. In-App (WebSocket)", INDIGO, INDIGO_LIGHT, [
            "Мгновенная доставка (< 100 мс)",
            "Всплывающие live-тосты",
            "Колокольчик со счётчиком",
            "История в БД + отметка прочтения"
        ]),
        ("2. Email (Nodemailer)", CYAN, CYAN_LIGHT, [
            "HTML и текстовый формат писем",
            "Поддержка реального SMTP",
            "Локальный email_outbox для стенда",
            "Тестовые режимы retry@ и fail@"
        ]),
        ("3. Web Push", GREEN, GREEN_LIGHT, [
            "Web Notifications API браузера",
            "Хранение подписок в SQLite",
            "Системные уведомления поверх окон",
            "Доставка даже при свёрнутой вкладке"
        ])
    ]
    for idx, (ctitle, col, bgcol, cbullets) in enumerate(cards):
        cx = 0.6 + idx * 4.15
        add_rect(s3, cx, 1.5, 3.85, 3.8, bgcol, border_color=col)
        add_rect(s3, cx, 1.5, 3.85, 0.6, col, rounded=False)
        add_text(s3, cx + 0.15, 1.6, 3.55, 0.4, ctitle, size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_bullets(s3, cx + 0.2, 2.3, 3.45, 2.8, cbullets, size=15, space=12)

    add_rect(s3, 0.6, 5.55, 12.1, 1.25, WHITE, border_color=INDIGO)
    add_text(s3, 0.85, 5.68, 11.6, 0.35, "Поддерживаемые доменные события и тонкая фильтрация (notification_preferences):", size=16, bold=True, color=INDIGO)
    add_text(
        s3, 0.85, 6.1, 11.6, 0.55,
        "• task.created / task.assigned (onAssign)   • task.status_changed (onStatus)   • task.deadline_soon < 24ч (onDeadline)",
        size=16, color=SLATE
    )

    # ==================== СЛАЙД 4: АРХИТЕКТУРА ====================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Архитектура и точки интеграции", "Слабая связанность: Event-Driven + Producer-Consumer", 4)
    add_rect(s4, 0.6, 1.5, 4.5, 5.2, WHITE, border_color=BORDER)
    add_text(s4, 0.85, 1.75, 4.0, 0.4, "Ключевые узлы системы", size=19, bold=True, color=INDIGO)
    add_bullets(s4, 0.85, 2.3, 4.0, 4.2, [
        "TaskService — CRUD задач, валидация дат (2020–2099) и планировщик дедлайнов",
        "DomainEventBus — публикация событий без привязки к каналам",
        "NotificationService — проверка настроек и постановка в очередь",
        "NotificationQueue — фоновый воркер с Retry",
        "WsGateway — Map<userId, Set<WS>> для всех вкладок пользователя"
    ], size=15, space=12)
    add_img_card(s4, "fig_2_7_arch.png", 5.4, 1.55, 7.25, 3.6)

    # ==================== СЛАЙД 5: ПОСЛЕДОВАТЕЛЬНОСТЬ ====================
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "Сценарий работы при создании задачи", "Диаграмма последовательностей (Sequence Diagram)", 5)
    add_img_card(s5, "fig_2_5_sequence.png", 1.2, 1.45, 10.9, 5.1)

    # ==================== СЛАЙД 6: ОЧЕРЕДЬ И RETRY ====================
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "Надёжность доставки: Очередь и механизм Retry", "Как система переживает временные сбои", 6)

    steps = [
        ("1. Enqueue", "status = pending\nattempts = 0", INDIGO_LIGHT, INDIGO),
        ("2. Попытка", "Вызов адаптера\n(WS / Email / Push)", AMBER_LIGHT, AMBER),
        ("3. Сбой → Retry", "attempts < 3:\nпауза + повтор", RED_LIGHT, RED),
        ("4. Итог", "sent (успех) или\nfailed + кнопка Retry", GREEN_LIGHT, GREEN)
    ]
    for i, (st_t, st_d, sbg, scol) in enumerate(steps):
        sx = 0.6 + i * 3.1
        add_rect(s6, sx, 1.5, 2.85, 1.35, sbg, border_color=scol)
        add_text(s6, sx + 0.1, 1.62, 2.65, 0.35, st_t, size=16, bold=True, color=scol, align=PP_ALIGN.CENTER)
        add_text(s6, sx + 0.1, 2.02, 2.65, 0.7, st_d, size=14, color=SLATE, align=PP_ALIGN.CENTER)

    add_img_card(s6, "fig_4_1_code_queue.png", 1.5, 3.1, 10.3, 4.1)

    # ==================== СЛАЙД 7: БАЗА ДАННЫХ ====================
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Модель данных SQLite (3НФ)", "7 нормализованных таблиц для задач, настроек и очереди", 7)
    add_img_card(s7, "fig_2_9_physical_db.png", 1.3, 1.45, 10.7, 4.9)

    # ==================== СЛАЙД 8: ЖИВОЙ ИНТЕРФЕЙС (ДОСКА) ====================
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Веб-интерфейс: Доска задач и Live-уведомления", "Реальный скриншот работающего приложения (localhost:3000)", 8)
    add_img_card(s8, "fig_4_4_ui_board.png", 0.6, 1.45, 8.6, 5.4)

    add_rect(s8, 9.45, 1.45, 3.3, 5.4, WHITE, border_color=INDIGO)
    add_text(s8, 9.65, 1.65, 2.9, 0.4, "Что реализовано в UI", size=18, bold=True, color=INDIGO)
    add_bullets(s8, 9.65, 2.2, 2.9, 4.4, [
        "Создание, редактирование (✎) и удаление задач",
        "Живой поиск + фильтры по статусу и исполнителю",
        "Бейджи «Скоро дедлайн» и «Просрочено»",
        "Колокольчик 🔔 со счётчиком и кнопкой «Прочитать все»",
        "Индикатор WS с авто-переподключением"
    ], size=14, space=12)

    # ==================== СЛАЙД 9: ЖИВОЙ ИНТЕРФЕЙС (МОДУЛЬ) ====================
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Веб-интерфейс: Модуль уведомлений", "Настройка каналов, живая очередь, метрики и Email Outbox", 9)
    add_img_card(s9, "fig_4_6_ui_module.png", 0.6, 1.45, 8.6, 5.4)

    add_rect(s9, 9.45, 1.45, 3.3, 5.4, WHITE, border_color=CYAN)
    add_text(s9, 9.65, 1.65, 2.9, 0.4, "Контроль доставки", size=18, bold=True, color=CYAN)
    add_bullets(s9, 9.65, 2.2, 2.9, 4.4, [
        "4 карточки метрик (% успеха, sent, pending, failed)",
        "Включение/отключение каналов и типов событий",
        "Кнопка «Повторить» для ручного Retry failed-заданий",
        "Экспорт журнала очереди в CSV одной кнопкой",
        "Предпросмотр всех отправленных Email"
    ], size=14, space=12)

    # ==================== СЛАЙД 10: ТЕСТИРОВАНИЕ И ОТЛАДКА ====================
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "Тестирование и отладка (ПК 2.3, ПК 2.4)", "Интеграционные автотесты на node:test с изолированной БД", 10)

    kpis = [
        ("9 / 9", "Автотестов пройдено (PASS)", GREEN, GREEN_LIGHT),
        ("100%", "Покрытие каналов и Retry", INDIGO, INDIGO_LIGHT),
        ("400", "Валидация дат, статусов, Email", CYAN, CYAN_LIGHT)
    ]
    for i, (num, lbl, kcol, kbg) in enumerate(kpis):
        kx = 0.6 + i * 4.15
        add_rect(s10, kx, 1.45, 3.85, 1.35, kbg, border_color=kcol)
        add_text(s10, kx, 1.55, 3.85, 0.6, num, size=34, bold=True, color=kcol, align=PP_ALIGN.CENTER)
        add_text(s10, kx + 0.1, 2.22, 3.65, 0.4, lbl, size=14, bold=True, color=SLATE, align=PP_ALIGN.CENTER)

    add_img_card(s10, "fig_4_3_test_terminal.png", 0.9, 3.05, 11.5, 4.1)

    # ==================== СЛАЙД 11: ИТОГИ (ТЁМНЫЙ) ====================
    s11 = prs.slides.add_slide(blank)
    set_bg(s11, NAVY)
    add_rect(s11, 0, 0, 0.25, 7.5, INDIGO, rounded=False)
    add_text(s11, 0.8, 0.55, 11.5, 0.6, "Итоги и освоенные компетенции", size=32, bold=True, color=WHITE)

    comps = [
        ("ПК 2.1", "Анализ требований, разработка ТЗ и UML-диаграмм (IDEF0, DFD, Use Case, Sequence)"),
        ("ПК 2.2", "Проектирование БД SQLite (3НФ), REST API, событийной шины и WebSocket-шлюза"),
        ("ПК 2.3", "Реализация модуля уведомлений, отладка race condition, ведение истории в Git"),
        ("ПК 2.4", "Разработка 9 тест-кейсов (9/9 PASS), протокол тестирования и отчёт по ГОСТ")
    ]
    for i, (code, desc) in enumerate(comps):
        col = i % 2
        row = i // 2
        cx = 0.8 + col * 6.0
        cy = 1.55 + row * 1.95
        add_rect(s11, cx, cy, 5.7, 1.65, SLATE, border_color=INDIGO)
        add_text(s11, cx + 0.25, cy + 0.2, 5.2, 0.4, code, size=20, bold=True, color=RGBColor(0xA5, 0xB4, 0xFC))
        add_text(s11, cx + 0.25, cy + 0.65, 5.2, 0.85, desc, size=15, color=RGBColor(0xE2, 0xE8, 0xF0))

    add_text(
        s11, 0.8, 5.85, 11.7, 0.8,
        "Спасибо за внимание! Готов продемонстрировать работу системы и ответить на вопросы.",
        size=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER
    )

    out_path = DOCS / "Презентация_защита.pptx"
    prs.save(out_path)
    print(f"Saved modern presentation to {out_path}")


if __name__ == "__main__":
    build()
