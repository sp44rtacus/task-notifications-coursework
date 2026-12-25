from pathlib import Path
from docx import Document
from docx.shared import Pt, Mm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
IMG = DOCS / "images"

DOC_CODE = "НЭК.ИСП-431.09.02.07.09.КР ПЗ"


def add_field(run, field_name):
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = field_name
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def add_gost_background_and_footer(section):
    section.different_first_page_header_footer = True

    # 1. Вставляем gost_frame_a4.png (210x297 мм) в header как фоновую картинку страницы (behindDoc="1")
    header = section.header
    hp = header.paragraphs[0]
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(0)

    frame_path = IMG / "gost_frame_a4.png"
    if frame_path.exists():
        run = hp.add_run()
        inline = run.add_picture(str(frame_path), width=Mm(210), height=Mm(297))
        # Превращаем wp:inline в wp:anchor с relativeFrom="page" и behindDoc="1"
        inline_el = inline._inline
        graphic = inline_el.find(qn("a:graphic"))
        docPr = inline_el.find(qn("wp:docPr"))
        extent = inline_el.find(qn("wp:extent"))
        cx = extent.get("cx")
        cy = extent.get("cy")
        docPr_id = docPr.get("id")
        docPr_name = docPr.get("name")

        anchor_xml = (
            f'<wp:anchor {nsdecls("wp", "a", "r")} distT="0" distB="0" distL="0" distR="0" '
            f'simplePos="0" relativeHeight="0" behindDoc="1" locked="1" layoutInCell="1" allowOverlap="1">'
            f'<wp:simplePos x="0" y="0"/>'
            f'<wp:positionH relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionH>'
            f'<wp:positionV relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionV>'
            f'<wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
            f'<wp:wrapNone/>'
            f'<wp:docPr id="{docPr_id}" name="{docPr_name}"/>'
            f'<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            f'</wp:anchor>'
        )
        anchor_el = parse_xml(anchor_xml)
        anchor_el.append(graphic)
        inline_el.getparent().replace(inline_el, anchor_el)

    # 2. В footer выводим только номер листа ровно в правую нижнюю ячейку штампа "Лист"
    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    fp.paragraph_format.right_indent = Mm(-1.5)
    r_num = fp.add_run()
    r_num.font.name = "Times New Roman"
    r_num.font.size = Pt(11)
    add_field(r_num, "PAGE")


def create_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = Mm(12)
    sec.bottom_margin = Mm(26)  # чётко над штампом ЕСКД (20 мм от низа)
    sec.left_margin = Mm(25)    # 5 мм от левой линии рамки (20 мм)
    sec.right_margin = Mm(10)   # 5 мм от правой линии рамки (5 мм)
    sec.header_distance = Mm(0)
    sec.footer_distance = Mm(6.8)

    add_gost_background_and_footer(sec)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(14)
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.space_before = Pt(0)
    return doc


def p_text(doc, text, indent=True, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=14):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(4)
    if indent:
        p.paragraph_format.first_line_indent = Mm(12.5)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)
    r.bold = bold
    return p


def h1(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.bold = True
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Mm(12.5)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.bold = True
    return p


def add_figure(doc, filename, caption, width_mm=150):
    img_path = IMG / filename
    if not img_path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(img_path), width=Mm(width_mm))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(6)
    r = cap.add_run(caption)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)


def add_table(doc, caption, headers, rows):
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(2)
    cap.paragraph_format.keep_with_next = True
    rc = cap.add_run(caption)
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(13)

    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        p = tbl.rows[0].cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.1
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11.5)
        r.bold = True

    for row in rows:
        cells = tbl.add_row().cells
        for i, val in enumerate(row):
            p = cells[i].paragraphs[0]
            p.paragraph_format.line_spacing = 1.1
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(11)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_code(doc, code_text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.left_indent = Mm(6)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(code_text.strip())
    r.font.name = "Consolas"
    r.font.size = Pt(9.5)


def build():
    doc = create_doc()

    # ==================== ТИТУЛЬНЫЙ ЛИСТ ====================
    tbl_top = doc.add_table(rows=1, cols=2)
    tbl_top.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = tbl_top.rows[0].cells
    c0.width = Mm(65)
    c1.width = Mm(105)
    if (IMG / "logo_nek.png").exists():
        c0.paragraphs[0].add_run().add_picture(str(IMG / "logo_nek.png"), width=Mm(58))
    p_col = c1.paragraphs[0]
    p_col.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_col.paragraph_format.line_spacing = 1.15
    r_col = p_col.add_run(
        "Государственное бюджетное профессиональное\n"
        "образовательное учреждение Новосибирской области\n"
        "«Новосибирский электромеханический колледж»\n"
        "(ГБПОУ НСО «НЭК»)"
    )
    r_col.font.name = "Times New Roman"
    r_col.font.size = Pt(12)

    for _ in range(2):
        doc.add_paragraph("")

    p_spec = doc.add_paragraph("Специальность 09.02.07 «Информационные системы и программирование»")
    p_spec.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_spec.runs[0].font.size = Pt(13)

    for _ in range(3):
        doc.add_paragraph("")

    p_title = doc.add_paragraph("ОТЧЕТ")
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.runs[0].font.size = Pt(18)
    p_title.runs[0].bold = True

    p_sub = doc.add_paragraph(
        "по курсовой работе\n"
        "ПМ.02 Осуществление интеграции программных модулей\n"
        "Тема 9. Разработка и интеграция модуля уведомлений в веб-приложение\n"
        "системы управления задачами"
    )
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.line_spacing = 1.25
    p_sub.runs[0].font.size = Pt(14)
    p_sub.runs[0].bold = True

    for _ in range(3):
        doc.add_paragraph("")

    tbl_sign = doc.add_table(rows=1, cols=2)
    tbl_sign.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_sign.rows[0].cells[0].width = Mm(85)
    tbl_sign.rows[0].cells[1].width = Mm(85)
    p_s = tbl_sign.rows[0].cells[1].paragraphs[0]
    p_s.paragraph_format.line_spacing = 1.25
    r_s = p_s.add_run(
        "Студента: Ундун С. А.\n"
        "Группы: ИСП-431\n"
        "Руководитель курсовой работы:\n"
        "_____________________________\n"
        "Проверил преподаватель:\n"
        "_____________________________\n"
        "Оценка: _____________________\n"
        "«___» _____________ 2026 г.\n\n"
        "_____________________________\n"
        "              (подпись)"
    )
    r_s.font.name = "Times New Roman"
    r_s.font.size = Pt(12.5)

    for _ in range(2):
        doc.add_paragraph("")

    p_city = doc.add_paragraph("г. Новосибирск 2026 г.")
    p_city.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_city.runs[0].font.size = Pt(13)
    doc.add_page_break()

    # ==================== СОДЕРЖАНИЕ ====================
    h1(doc, "СОДЕРЖАНИЕ")
    toc = [
        "ВВЕДЕНИЕ",
        "РАЗДЕЛ 1. АНАЛИЗ ПРЕДМЕТНОЙ ОБЛАСТИ",
        "   1.1 Общие сведения о системе и задачах автоматизации",
        "   1.2 Организация труда и ролевая модель",
        "   1.3 Структура и взаимодействие компонентов",
        "   1.4 Уровень автоматизации и выбор стека",
        "   1.5 Постановка цели и определение задач разработки",
        "РАЗДЕЛ 2. ПРОЕКТИРОВАНИЕ ИНФОРМАЦИОННОЙ СИСТЕМЫ",
        "   2.1 Функциональное моделирование (IDEF0, DFD)",
        "   2.2 Объектно-ориентированное проектирование (UML)",
        "   2.3 Проектирование базы данных (ER, Логическая, Физическая, 3НФ)",
        "РАЗДЕЛ 3. РАЗРАБОТКА МАКЕТА ИНТЕРФЕЙСА",
        "   3.1 UI/UX концепция веб-приложения",
        "   3.2 Прототипирование интерфейса",
        "   3.3 Визуальный дизайн",
        "РАЗДЕЛ 4. РАЗРАБОТКА, ОТЛАДКА И ТЕСТИРОВАНИЕ ВЕБ-ПРИЛОЖЕНИЯ",
        "   4.1 Реализация веб-приложения и модуля уведомлений",
        "   4.2 Обзор входных и выходных данных",
        "   4.3 Отладка программных модулей",
        "   4.4 Оптимизация и рефакторинг кода",
        "   4.5 Тестирование ПО",
        "РАЗДЕЛ 5. ОЦЕНКА ЗАТРАТ НА РАЗРАБОТКУ АВТОМАТИЗИРОВАННОЙ СИСТЕМЫ",
        "   5.1 Расчёт трудоёмкости (PM) по модели COCOMO II",
        "   5.2 Расчёт времени (TM) и стоимости разработки",
        "   5.3 Составление итоговой сметы",
        "ЗАКЛЮЧЕНИЕ",
        "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ",
        "ПРИЛОЖЕНИЯ",
    ]
    for line in toc:
        p = doc.add_paragraph(line)
        p.paragraph_format.line_spacing = 1.25
        p.runs[0].font.size = Pt(13)
    doc.add_page_break()

    # ==================== ВВЕДЕНИЕ ====================
    h1(doc, "ВВЕДЕНИЕ")
    p_text(doc, "Целью курсовой работы по профессиональному модулю ПМ.02 «Осуществление интеграции программных модулей» (компетенции ПК 2.1, ПК 2.2, ПК 2.3, ПК 2.4) является закрепление теоретических знаний и приобретение практических навыков в области проектирования точек интеграции, разработки асинхронного модуля уведомлений и его встраивания в веб-приложение системы управления задачами.")
    p_text(doc, "Для достижения поставленной цели в ходе выполнения курсовой работы решались следующие задачи: анализ требований к многоканальным уведомлениям (Email, Web Push, внутрисистемные In-App); построение функциональных (IDEF0, DFD) и объектно-ориентированных (UML) моделей; проектирование нормализованной реляционной базы данных в третьей нормальной форме (3НФ); программная реализация клиент-серверного веб-приложения «TaskFlow Notify» с очередью сообщений, механизмом повторных попыток (Retry) и WebSocket-шлюзом; отладка, комплексное интеграционное тестирование и экономическая оценка трудоёмкости разработки по методике COCOMO II.")
    p_text(doc, "Нормативную и методическую основу работы составили: Федеральный закон от 27.07.2006 № 149-ФЗ «Об информации, информационных технологиях и о защите информации»; ГОСТ 34.601-90 «Автоматизированные системы. Стадии создания»; ГОСТ 19.701-90 (ЕСПД); ГОСТ Р ИСО/МЭК 25010-2015 «Модели качества систем и программных продуктов»; Положение о курсовом проектировании ГБПОУ НСО «НЭК».")

    # ==================== РАЗДЕЛ 1 ====================
    doc.add_page_break()
    h1(doc, "РАЗДЕЛ 1. АНАЛИЗ ПРЕДМЕТНОЙ ОБЛАСТИ")
    h2(doc, "1.1 Общие сведения о системе и задачах автоматизации")
    p_text(doc, "Разрабатываемая система «TaskFlow Notify» представляет собой веб-приложение для управления задачами проектной команды с интегрированным модулем многоканальных уведомлений. Основными объектами автоматизации являются жизненный цикл задачи (создание, назначение исполнителя, смена статуса, контроль сроков) и процесс гарантированной доставки оповещений участникам.")
    p_text(doc, "Ключевая проблема традиционных таск-менеджеров без выделенного модуля уведомлений — жёсткая связность бизнес-логики и транспорта отправки. Синхронный вызов SMTP-сервера внутри HTTP-запроса увеличивает время отклика интерфейса и приводит к потере сообщений при временной недоступности почтового шлюза.")

    h2(doc, "1.2 Организация труда и ролевая модель")
    p_text(doc, "В рамках информационной системы выделяются три основные роли: Руководитель (Team Lead) — создаёт задачи, назначает исполнителей и контролирует дедлайны; Исполнитель (Developer) — переводит задачи по статусам (todo → in_progress → done) и получает уведомления; Администратор — контролирует состояние очереди сообщений (notification_jobs) и журнал исходящих писем (email_outbox).")

    h2(doc, "1.3 Структура и взаимодействие компонентов")
    p_text(doc, "Организационная структура команды разработки и контур взаимодействия модулей приведены на рисунке 1.1. Взаимодействие между основным приложением и модулем уведомлений построено через событийную шину DomainEventBus, что исключает прямые зависимости между сервисом задач и адаптерами каналов.")
    add_figure(doc, "fig_1_1_org.png", "Рисунок 1.1 — Структура команды и единый информационный контур системы")

    h2(doc, "1.4 Уровень автоматизации и выбор стека")
    p_text(doc, "Серверная часть реализована на платформе Node.js v24.20.0 и фреймворке Express 4. Использование встроенного в Node.js 24 модуля node:sqlite обеспечивает транзакционную целостность без внешних служб СУБД. Для доставки уведомлений в реальном времени применён протокол WebSocket (библиотека ws), для формирования Email-сообщений — библиотека nodemailer, для автоматизированного тестирования — встроенный раннер node:test.")

    h2(doc, "1.5 Постановка цели и определение задач разработки")
    p_text(doc, "Цель разработки — создание отказоустойчивого веб-приложения «TaskFlow Notify», разделяющего синхронную обработку задач и асинхронную доставку уведомлений. Для этого необходимо: спроектировать 7-табличную схему БД SQLite; реализовать REST API и WebSocket-шлюз; разработать очередь сообщений с политикой Retry (до 3 попыток); реализовать адаптеры каналов In-App, Email и Web Push; провести тестирование и отладку.")

    # ==================== РАЗДЕЛ 2 ====================
    doc.add_page_break()
    h1(doc, "РАЗДЕЛ 2. ПРОЕКТИРОВАНИЕ ИНФОРМАЦИОННОЙ СИСТЕМЫ")
    h2(doc, "2.1 Функциональное моделирование")
    p_text(doc, "Функциональное моделирование выполнено в нотации IDEF0. Контекстная диаграмма А0 (рисунок 2.1) отражает главную функцию системы: «Управление задачами и доставка уведомлений». Декомпозиция диаграммы А0 (рисунок 2.2) раскрывает четыре последовательных процесса: А1 «Создание и обновление задачи», А2 «Фильтрация настроек каналов», А3 «Постановка в очередь и Retry», А4 «Доставка по каналам WS / Email / Push».")
    add_figure(doc, "fig_2_1_idef0_a0.png", "Рисунок 2.1 — Контекстная диаграмма IDEF0 A-0")
    add_figure(doc, "fig_2_2_idef0_decomp.png", "Рисунок 2.2 — IDEF0, декомпозиция диаграммы А0")
    p_text(doc, "Диаграмма потоков данных (DFD, рисунок 2.3) демонстрирует движение данных между внешними сущностями (Пользователь, Исполнитель), процессами обработки и накопителями данных SQLite (D1–D3).")
    add_figure(doc, "fig_2_3_dfd.png", "Рисунок 2.3 — Диаграмма потоков данных (DFD)")

    h2(doc, "2.2 Объектно-ориентированное проектирование (UML)")
    p_text(doc, "Диаграмма вариантов использования (Use Case, рисунок 2.4) описывает сценарии взаимодействия ролей с системой. Диаграмма последовательностей (Sequence Diagram, рисунок 2.5) детализирует асинхронный цикл доставки уведомлений после создания задачи через REST API.")
    add_figure(doc, "fig_2_4_usecase.png", "Рисунок 2.4 — Диаграмма вариантов использования (Use Case)")
    add_figure(doc, "fig_2_5_sequence.png", "Рисунок 2.5 — Диаграмма последовательностей доставки уведомлений")
    p_text(doc, "Диаграмма классов (рисунок 2.6) раскрывает структуру сервисов TaskService, NotificationService, NotificationQueue, WsGateway и адаптеров каналов. Структурная диаграмма многоуровневой архитектуры представлена на рисунке 2.7.")
    add_figure(doc, "fig_2_6_class.png", "Рисунок 2.6 — Диаграмма классов модуля уведомлений")
    add_figure(doc, "fig_2_7_arch.png", "Рисунок 2.7 — Структурная диаграмма архитектуры приложения")

    h2(doc, "2.3 Проектирование базы данных")
    p_text(doc, "Концептуальная ER-диаграмма в нотации Питера Чена приведена на рисунке 2.8, а физическая модель базы данных SQLite — на рисунке 2.9. Схема приведена к третьей нормальной форме (3НФ): все атрибуты атомарны (1НФ), неключевые поля полностью зависят от простых первичных ключей id (2НФ), отсутствуют транзитивные зависимости — настройки каналов вынесены в notification_preferences, а очередь заданий — в notification_jobs (3НФ).")
    add_figure(doc, "fig_2_8_er_chen.png", "Рисунок 2.8 — ER-диаграмма базы данных в нотации Чена")
    add_figure(doc, "fig_2_9_physical_db.png", "Рисунок 2.9 — Физическая модель базы данных SQLite")

    # ==================== РАЗДЕЛ 3 ====================
    doc.add_page_break()
    h1(doc, "РАЗДЕЛ 3. РАЗРАБОТКА МАКЕТА ИНТЕРФЕЙСА")
    h2(doc, "3.1 UI/UX концепция веб-приложения")
    p_text(doc, "Интерфейс приложения спроектирован по принципу модульного рабочего стола: верхняя панель содержит переключатель активного пользователя, индикатор состояния WebSocket-соединения и колокольчик уведомлений со счётчиком непрочитанных; основная область разделена на вкладки «Доска задач» и «Модуль уведомлений».")
    h2(doc, "3.2 Прототипирование интерфейса")
    p_text(doc, "Каркасный макет (wireframe) основного экрана представлен на рисунке 3.1. Слева расположена форма создания задачи и кнопка проверки дедлайнов, справа — карточки задач с фильтрами по статусу и исполнителю.")
    add_figure(doc, "fig_3_1_wireframe.png", "Рисунок 3.1 — Каркас интерфейса системы TaskFlow Notify")
    h2(doc, "3.3 Визуальный дизайн")
    p_text(doc, "Цветовая палитра построена на контрастном индиго (#4F46E5) и нейтральном светло-сером фоне (#F1F5F9). Семантические цвета применяются для приоритетов (красный — высокий, жёлтый — средний, зелёный — низкий) и статусов заданий очереди (sent, pending, failed).")

    # ==================== РАЗДЕЛ 4 ====================
    doc.add_page_break()
    h1(doc, "РАЗДЕЛ 4. РАЗРАБОТКА, ОТЛАДКА И ТЕСТИРОВАНИЕ ВЕБ-ПРИЛОЖЕНИЯ")
    h2(doc, "4.1 Реализация веб-приложения и модуля уведомлений")
    p_text(doc, "Серверная логика разделена на изолированные модули: src/db/database.js (инициализация SQLite), src/events/eventBus.js (шина событий), src/services/taskService.js (CRUD задач и проверка дедлайнов), src/notifications/notificationQueue.js (воркер очереди и Retry), src/ws/wsGateway.js (WebSocket-шлюз) и src/routes/api.js (REST API).")
    p_text(doc, "На рисунке 4.1 представлен скриншот работающей доски задач с открытым центром уведомлений и активным WebSocket-подключением. На рисунке 4.2 показан интерфейс модуля уведомлений с настройками каналов, таблицей очереди notification_jobs и журналом исходящих писем email_outbox.")
    add_figure(doc, "fig_4_4_ui_board.png", "Рисунок 4.1 — Главный экран: доска задач и центр уведомлений (WebSocket)")
    add_figure(doc, "fig_4_6_ui_module.png", "Рисунок 4.2 — Модуль уведомлений: настройки каналов, очередь и Email Outbox")
    add_figure(doc, "fig_4_1_code_queue.png", "Рисунок 4.3 — Реализация обработчика очереди и Retry (notificationQueue.js)")
    add_figure(doc, "fig_4_2_code_ws.png", "Рисунок 4.4 — Адресная доставка уведомлений по WebSocket (wsGateway.js)")

    h2(doc, "4.2 Обзор входных и выходных данных")
    p_text(doc, "Входными данными являются JSON-запросы REST API (параметры задачи, идентификаторы исполнителей, пользовательские настройки каналов inApp, email, push и emailAddress). Выходными данными выступают HTTP-ответы JSON, WebSocket-фреймы (notification:new, push:dispatch, queue:updated), записи истории в таблице notifications и сформированные письма в таблице email_outbox.")

    h2(doc, "4.3 Отладка программных модулей")
    p_text(doc, "В процессе отладки при прогоне интеграционного теста TC-03 была выявлена гонка состояний (race condition) при остановке сервера: фоновый интервал NotificationQueue успевал запустить асинхронный цикл processPendingJobs() до вызова queue.stop(), что вызывало исключение «ERR_INVALID_STATE: database is not open». Введение флага жизненного цикла this.stopped и защитных проверок перед запросами к SQLite полностью устранило ошибку.")
    p_text(doc, "Также была отлажена проверка ролевой/пользовательской изоляции WebSocket-сессий и реализован автономный режим EmailChannel (jsonTransport с сохранением писем в email_outbox) для демонстрации без внешнего SMTP-сервера.")

    h2(doc, "4.4 Оптимизация и рефакторинг кода")
    p_text(doc, "В рамках рефакторинга выполнена декомпозиция каналов доставки на независимые адаптеры с единым интерфейсом send(job, payload). Пакетная выборка заданий из очереди ограничена (LIMIT 20) с фильтрацией по индексу nextRunAt, а соединение с базой данных централизовано через фабрику createApp() с поддержкой :memory: для тестов.")

    h2(doc, "4.5 Тестирование ПО")
    p_text(doc, "Интеграционное тестирование реализовано на базе встроенного модуля node:test (tests/notifications.test.js). Протокол успешного выполнения 6 автоматических тестов представлен на рисунке 4.5 и в таблице 4.1:")
    add_figure(doc, "fig_4_3_test_terminal.png", "Рисунок 4.5 — Протокол автоматизированного тестирования (npm test, 6/6 PASS)")
    add_code(doc, """
▶ TaskFlow Notify — Интеграционное тестирование модуля уведомлений
  ✔ TC-01: Создание задачи ставит задания в очередь по всем активным каналам и доставляет их (476.84ms)
  ✔ TC-02: Настройки каналов пользователя фильтруют очередь доставки (139.98ms)
  ✔ TC-03: Доставка In-App уведомления в реальном времени по WebSocket (91.95ms)
  ✔ TC-04: Механизм повторных попыток (Retry) успешно доставляет письмо после временного сбоя (155.79ms)
  ✔ TC-05: При исчерпании попыток задание переходит в статус failed с текстом ошибки (247.99ms)
  ✔ TC-06: Смена статуса, отметка прочтения и проверка дедлайнов работают корректно (285.98ms)
ℹ tests 6 | pass 6 | fail 0 | duration_ms 1407.89ms
""")
    add_table(
        doc,
        "Таблица 4.1 — Сводка результатов тестирования модуля уведомлений",
        ["ID", "Сценарий", "Проверяемый механизм", "Статус"],
        [
            ("TC-01", "Создание задачи", "Очередь + 3 канала (In-App, Email, Push)", "PASS"),
            ("TC-02", "Настройки каналов", "Фильтрация по notification_preferences", "PASS"),
            ("TC-03", "WebSocket-доставка", "Мгновенное получение notification:new", "PASS"),
            ("TC-04", "Временный сбой SMTP", "Механизм Retry (attempts=2, status=sent)", "PASS"),
            ("TC-05", "Постоянный сбой", "Переход в failed после 3 попыток", "PASS"),
            ("TC-06", "Статус и дедлайны", "События статуса, read-all, check-deadlines", "PASS"),
        ]
    )

    # ==================== РАЗДЕЛ 5 (COCOMO II) ====================
    doc.add_page_break()
    h1(doc, "РАЗДЕЛ 5. ОЦЕНКА ЗАТРАТ НА РАЗРАБОТКУ АВТОМАТИЗИРОВАННОЙ СИСТЕМЫ")
    h2(doc, "5.1 Расчёт трудоёмкости (PM) по модели COCOMO II")
    p_text(doc, "Оценка затрат выполнена с применением параметрической модели COCOMO II (Post-Architecture). Объём собственного исходного кода проекта составляет Size = 2.5 KLOC (2 500 строк кода на JS/HTML/CSS). Базовые коэффициенты: A = 2.94, B = 0.91. Факторы масштаба приведены в таблице 5.1.")
    add_table(
        doc,
        "Таблица 5.1 — Оценка факторов масштаба проекта TaskFlow Notify",
        ["Фактор", "Обоснование", "Уровень", "Значение"],
        [
            ("PREC (Прецедентность)", "Типовая архитектура SPA + REST + Очередь", "Номинальный", "3.72"),
            ("FLEX (Гибкость)", "Чёткие требования ТЗ к 3 каналам", "Высокий", "2.03"),
            ("RESL (Разрешение рисков)", "Ранняя проверка node:sqlite и ws", "Высокий", "2.83"),
            ("TEAM (Сплочённость)", "Единый стандарт кодирования и Git", "Очень высокий", "1.10"),
            ("PMAT (Зрелость процессов)", "Итеративная разработка и автотесты", "Номинальный", "4.68"),
        ]
    )
    p_text(doc, "Сумма факторов масштаба: ΣSFi = 3.72 + 2.03 + 2.83 + 1.10 + 4.68 = 14.36. Показатель степени: E = 0.91 + 0.01 × 14.36 = 1.0536. Произведение множителей трудоёмкости (EAF) с учётом высокой квалификации и использования современных инструментов (ACAP=0.85, PCAP=0.88, TOOL=0.90) составляет EAF = 0.6732. Трудоёмкость: PM = 2.94 × (2.5)^1.0536 × 0.6732 ≈ 5.20 человеко-месяца.")

    h2(doc, "5.2 Расчёт времени (TM) и стоимости разработки")
    p_text(doc, "Календарная длительность по модели COCOMO II: TM = 3.67 × (5.20)^0.3087 ≈ 6.1 месяцев при стандартном темпе. Для учебного проекта на базе готовых библиотек (Express, ws, nodemailer) пооперационная плановая трудоёмкость составила 120 академических часов при ставке разработчика 650 руб./час. Основная зарплата: 120 × 650 = 78 000 руб.")

    h2(doc, "5.3 Составление итоговой сметы")
    add_table(
        doc,
        "Таблица 5.2 — Сводная смета проекта TaskFlow Notify",
        ["Статья затрат", "Методика расчёта", "Сумма, руб."],
        [
            ("Оплата труда разработчика", "120 часов × 650 руб./час", "78 000"),
            ("Амортизация ПК и электроэнергия", "Рабочая станция и сеть", "4 500"),
            ("Лицензионное ПО", "Стек с открытым кодом (MIT / Open Source)", "0"),
            ("Резерв на непредвиденные расходы", "10% от прямых затрат", "8 250"),
            ("Итого сметная стоимость", "Совокупные затраты", "90 750"),
        ]
    )

    # ==================== ЗАКЛЮЧЕНИЕ ====================
    doc.add_page_break()
    h1(doc, "ЗАКЛЮЧЕНИЕ")
    p_text(doc, "В ходе выполнения курсовой работы по ПМ.02 спроектировано, реализовано, отлажено и протестировано веб-приложение системы управления задачами «TaskFlow Notify» с интегрированным многоканальным модулем уведомлений.")
    p_text(doc, "Программа работы выполнена в полном объёме: проведён анализ предметной области (раздел 1); построены модели IDEF0, DFD, UML и нормализованная схема БД в 3НФ (раздел 2); разработан макет и визуальный дизайн интерфейса (раздел 3); реализован программный комплекс с очередью сообщений, механизмом Retry и WebSocket-шлюзом, проведены отладка и 6 автоматических тестов (раздел 4); выполнена экономическая оценка по COCOMO II (раздел 5).")
    p_text(doc, "Поставленные цели достигнуты, профессиональные компетенции ПК 2.1, ПК 2.2, ПК 2.3 и ПК 2.4 освоены в полном объёме.")

    # ==================== СПИСОК ИСТОЧНИКОВ ====================
    doc.add_page_break()
    h1(doc, "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ")
    sources = [
        "1. Федеральный закон от 27.07.2006 № 149-ФЗ «Об информации, информационных технологиях и о защите информации».",
        "2. Федеральный государственный образовательный стандарт СПО по специальности 09.02.07 «Информационные системы и программирование».",
        "3. ГОСТ 34.601-90. Автоматизированные системы. Стадии создания. — М.: Стандартинформ, 2009.",
        "4. ГОСТ 19.701-90. Единая система программной документации. Схемы алгоритмов, программ, данных и систем.",
        "5. ГОСТ 2.104-2006. Единая система конструкторской документации. Основные надписи.",
        "6. ГОСТ Р ИСО/МЭК 25010-2015. Модели качества систем и программных продуктов.",
        "7. Дейт К. Дж. Введение в системы баз данных. — М.: Вильямс, 2018.",
        "8. Мартин Р. Чистая архитектура. Искусство разработки программного обеспечения. — СПб.: Питер, 2020.",
        "9. Фаулер М. Архитектура корпоративных программных приложений. — М.: Вильямс, 2019.",
        "10. Буч Г., Рамбо Д., Якобсон И. Язык UML. Руководство пользователя. — М.: ДМК Пресс, 2018.",
        "11. Вигерс К., Битти Дж. Разработка требований к программному обеспечению. — СПб.: БХВ-Петербург, 2019.",
        "12. Соммервилл И. Инженерия программного обеспечения. — М.: Вильямс, 2018.",
        "13. Документация Node.js v24 (node:sqlite, node:test, node:events) [Электронный ресурс]. — URL: https://nodejs.org/api/",
        "14. Документация Express.js [Электронный ресурс]. — URL: https://expressjs.com/",
        "15. RFC 6455. The WebSocket Protocol [Электронный ресурс]. — URL: https://datatracker.ietf.org/doc/html/rfc6455",
        "16. Документация Nodemailer [Электронный ресурс]. — URL: https://nodemailer.com/",
        "17. MDN Web Docs: Web Notifications API [Электронный ресурс]. — URL: https://developer.mozilla.org/ru/docs/Web/API/Notifications_API",
        "18. Center for Software Engineering, USC. COCOMO II Model Definition Manual.",
    ]
    for s in sources:
        p_text(doc, s, indent=False, size=13)

    # ==================== ПРИЛОЖЕНИЯ (новая секция БЕЗ рамки и штампа) ====================
    sec_app = doc.add_section(WD_SECTION.NEW_PAGE)
    sec_app.page_width = Mm(210)
    sec_app.page_height = Mm(297)
    sec_app.top_margin = Mm(20)
    sec_app.bottom_margin = Mm(20)
    sec_app.left_margin = Mm(25)
    sec_app.right_margin = Mm(15)
    sec_app.footer_distance = Mm(12)
    sec_app.different_first_page_header_footer = True

    sec_app.header.is_linked_to_previous = False
    sec_app.first_page_header.is_linked_to_previous = False
    sec_app.footer.is_linked_to_previous = False
    sec_app.first_page_footer.is_linked_to_previous = False

    fp_app = sec_app.footer.paragraphs[0]
    fp_app.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_app_num = fp_app.add_run()
    r_app_num.font.name = "Times New Roman"
    r_app_num.font.size = Pt(12)
    add_field(r_app_num, "PAGE")

    for _ in range(7):
        doc.add_paragraph("")
    h1(doc, "ПРИЛОЖЕНИЯ")
    doc.add_page_break()

    h2(doc, "ПРИЛОЖЕНИЕ А. Руководство пользователя (оператора) «TaskFlow Notify»")
    p_text(doc, "1. Назначение: веб-приложение предназначено для ведения задач команды и получения уведомлений в реальном времени (In-App), по электронной почте (Email) и в браузере (Web Push).")
    p_text(doc, "2. Запуск и работа: открыть http://localhost:3000 в современном браузере. В верхней панели выбрать активного пользователя. На вкладке «Доска задач» создать задачу, назначить исполнителя, изменить статус или нажать «Проверить дедлайны сейчас». На вкладке «Модуль уведомлений» настроить каналы доставки, просмотреть таблицу очереди notification_jobs и журнал отправленных писем email_outbox.")

    h2(doc, "ПРИЛОЖЕНИЕ Б. Руководство системного программиста")
    p_text(doc, "1. Требования к среде: ОС Windows 10/11 или Linux, Node.js версии 24.0+, свободный сетевой порт 3000 (или заданный в переменной окружения PORT).")
    p_text(doc, "2. Развёртывание: выполнить в корне проекта «npm install», затем «npm start» для запуска сервера и «npm test» для прогона интеграционных тестов. Для реального SMTP задать переменные SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS.")

    h2(doc, "ПРИЛОЖЕНИЕ В. Руководство программиста")
    p_text(doc, "Система построена по модульному принципу: точки расширения каналов находятся в каталоге src/notifications/channels/. Для добавления нового канала (например, Telegram или SMS) достаточно реализовать класс с методом async send(job, payload) и зарегистрировать его в объекте channels в файле src/app.js.")

    h2(doc, "ПРИЛОЖЕНИЕ Г. Примеры входных и выходных данных")
    add_code(doc, """
// Пример входного JSON-запроса POST /api/tasks
{
  "title": "Настроить WebSocket-шлюз",
  "description": "Обеспечить доставку уведомлений в реальном времени",
  "priority": "high",
  "assigneeId": 2,
  "creatorId": 1
}

// Пример выходного WebSocket-события (notification:new)
{
  "type": "notification:new",
  "data": {
    "id": 1,
    "userId": 2,
    "taskId": 4,
    "eventType": "task.created",
    "title": "Новая задача #4: Настроить WebSocket-шлюз",
    "isRead": 0
  }
}
""")

    out_main = DOCS / "Пояснительная_записка.docx"
    doc.save(out_main)
    print(f"Saved GOST report to {out_main}")


if __name__ == "__main__":
    build()
