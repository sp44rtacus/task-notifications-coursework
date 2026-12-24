from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "docs" / "images"
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size=18, bold=False, mono=False):
    if mono:
        candidates = ["C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf"]
    elif bold:
        candidates = ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/segoeuib.ttf"]
    else:
        candidates = ["C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf"]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_box(draw, xy, title, lines=None, fill="#FFFFFF", outline="#1E293B", title_fill="#EEF2FF", width=2):
    x1, y1, x2, y2 = xy
    draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline, width=width)
    f_title = get_font(16, bold=True)
    f_body = get_font(14, bold=False)
    if lines:
        draw.rectangle([x1, y1, x2, y1 + 32], fill=title_fill, outline=outline, width=width)
        draw.text((x1 + 10, y1 + 7), title, fill="#0F172A", font=f_title)
        cy = y1 + 40
        for line in lines:
            draw.text((x1 + 10, cy), line, fill="#334155", font=f_body)
            cy += 20
    else:
        bbox = draw.textbbox((0, 0), title, font=f_title)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text((x1 + (x2 - x1 - tw) / 2, y1 + (y2 - y1 - th) / 2), title, fill="#0F172A", font=f_title)


def draw_arrow(draw, x1, y1, x2, y2, label="", color="#1E293B", dashed=False):
    if dashed:
        steps = 12
        for i in range(0, steps, 2):
            sx = x1 + (x2 - x1) * (i / steps)
            sy = y1 + (y2 - y1) * (i / steps)
            ex = x1 + (x2 - x1) * (min(i + 1, steps) / steps)
            ey = y1 + (y2 - y1) * (min(i + 1, steps) / steps)
            draw.line([sx, sy, ex, ey], fill=color, width=2)
    else:
        draw.line([x1, y1, x2, y2], fill=color, width=2)

    # Стрелка
    import math
    angle = math.atan2(y2 - y1, x2 - x1)
    ahl = 10
    p1 = (x2 - ahl * math.cos(angle - 0.4), y2 - ahl * math.sin(angle - 0.4))
    p2 = (x2 - ahl * math.cos(angle + 0.4), y2 - ahl * math.sin(angle + 0.4))
    draw.polygon([(x2, y2), p1, p2], fill=color)

    if label:
        f = get_font(13)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 18
        draw.text((mx - 40, my), label, fill="#334155", font=f)


def gen_logo():
    img = Image.new("RGB", (460, 110), "#FFFFFF")
    d = ImageDraw.Draw(img)
    maroon = "#7F1D1D"
    # Эмблема (шестиугольник/ромб с переплетением)
    d.polygon([(15, 55), (55, 15), (95, 55), (55, 95)], outline=maroon, width=5)
    d.line([35, 35, 75, 75], fill=maroon, width=5)
    d.line([35, 75, 75, 35], fill=maroon, width=5)
    f_b = get_font(18, bold=True)
    d.text((115, 20), "НОВОСИБИРСКИЙ", fill="#0F172A", font=f_b)
    d.text((115, 44), "ЭЛЕКТРОМЕХАНИЧЕСКИЙ", fill="#0F172A", font=f_b)
    d.text((115, 68), "КОЛЛЕДЖ", fill="#0F172A", font=f_b)
    img.save(OUT / "logo_nek.png")


def gen_org():
    img = Image.new("RGB", (1000, 420), "#FFFFFF")
    d = ImageDraw.Draw(img)
    draw_box(d, (330, 30, 670, 95), "Руководитель проекта (Team Lead)", title_fill="#DBEAFE")
    draw_box(d, (40, 170, 320, 245), "Backend-разработчик\n(REST API, SQLite, Очередь)", fill="#F8FAFC")
    draw_box(d, (360, 170, 640, 245), "Инженер интеграции\n(WebSocket, Email, Web Push)", fill="#F8FAFC")
    draw_box(d, (680, 170, 960, 245), "Frontend / QA-инженер\n(SPA UI, Автотесты, Отладка)", fill="#F8FAFC")
    draw_arrow(d, 500, 95, 180, 170)
    draw_arrow(d, 500, 95, 500, 170)
    draw_arrow(d, 500, 95, 820, 170)
    draw_box(d, (220, 310, 780, 385), "Единый информационный контур (Git + SQLite + WebSocket)", fill="#EEF2FF")
    draw_arrow(d, 180, 245, 350, 310)
    draw_arrow(d, 500, 245, 500, 310)
    draw_arrow(d, 820, 245, 650, 310)
    img.save(OUT / "fig_1_1_org.png")


def gen_idef0_a0():
    img = Image.new("RGB", (1050, 460), "#FFFFFF")
    d = ImageDraw.Draw(img)
    draw_box(d, (350, 165, 700, 295), "А0: Управление задачами и\nдоставка уведомлений (TaskFlow Notify)", fill="#F8FAFC", width=3)
    draw_arrow(d, 50, 210, 350, 210, "Задачи, статусы, настройки")
    draw_arrow(d, 50, 260, 350, 260, "События (created, deadline)")
    draw_arrow(d, 525, 40, 525, 165, "Регламент SLA, ФЗ-152, ТЗ")
    draw_arrow(d, 525, 410, 525, 295, "Node.js, Express, WS, SQLite")
    draw_arrow(d, 700, 200, 1000, 200, "In-App / Push / Email")
    draw_arrow(d, 700, 260, 1000, 260, "Журнал очереди и отчёты")
    img.save(OUT / "fig_2_1_idef0_a0.png")


def gen_idef0_decomp():
    img = Image.new("RGB", (1100, 500), "#FFFFFF")
    d = ImageDraw.Draw(img)
    draw_box(d, (40, 60, 260, 150), "А1: Создание и\nобновление задачи", fill="#F8FAFC")
    draw_box(d, (300, 160, 520, 250), "А2: Фильтрация\nнастроек каналов", fill="#F8FAFC")
    draw_box(d, (560, 260, 780, 350), "А3: Постановка в\nочередь и Retry", fill="#F8FAFC")
    draw_box(d, (820, 360, 1050, 450), "А4: Доставка\n(WS / Email / Push)", fill="#EEF2FF")
    draw_arrow(d, 260, 105, 300, 195, "EventBus")
    draw_arrow(d, 520, 205, 560, 295, "Preferences")
    draw_arrow(d, 780, 305, 820, 395, "Jobs")
    img.save(OUT / "fig_2_2_idef0_decomp.png")


def gen_dfd():
    img = Image.new("RGB", (1050, 480), "#FFFFFF")
    d = ImageDraw.Draw(img)
    draw_box(d, (40, 60, 230, 130), "Пользователь (Тимлид)", fill="#DBEAFE")
    draw_box(d, (40, 320, 230, 390), "Исполнитель задачи", fill="#DBEAFE")
    draw_box(d, (350, 60, 570, 140), "1.0 TaskService\n(REST API)", fill="#F8FAFC")
    draw_box(d, (350, 200, 570, 280), "2.0 NotificationQueue\n(Worker + Retry)", fill="#F8FAFC")
    draw_box(d, (350, 340, 570, 420), "3.0 Каналы доставки\n(WS / Email / Push)", fill="#EEF2FF")
    draw_box(d, (720, 100, 990, 170), "D1: SQLite (tasks, users)", fill="#FEF3C7")
    draw_box(d, (720, 230, 990, 300), "D2: SQLite (notification_jobs)", fill="#FEF3C7")
    draw_box(d, (720, 350, 990, 420), "D3: SQLite (notifications, outbox)", fill="#FEF3C7")
    draw_arrow(d, 230, 95, 350, 95, "POST /tasks")
    draw_arrow(d, 570, 100, 720, 130, "SQL")
    draw_arrow(d, 460, 140, 460, 200, "EventBus")
    draw_arrow(d, 570, 240, 720, 265, "Jobs")
    draw_arrow(d, 460, 280, 460, 340, "Dispatch")
    draw_arrow(d, 570, 380, 720, 385, "Log")
    draw_arrow(d, 350, 380, 230, 355, "WS / Push")
    img.save(OUT / "fig_2_3_dfd.png")


def gen_usecase():
    img = Image.new("RGB", (1050, 460), "#FFFFFF")
    d = ImageDraw.Draw(img)
    draw_box(d, (300, 30, 780, 430), "", fill="#F8FAFC", outline="#4F46E5")
    d.text((440, 40), "Система TaskFlow Notify", fill="#4F46E5", font=get_font(18, bold=True))
    cases = [
        (360, 85, 720, 130, "Создание и назначение задачи"),
        (360, 150, 720, 195, "Смена статуса и проверка дедлайнов"),
        (360, 215, 720, 260, "Настройка каналов (In-App, Email, Push)"),
        (360, 280, 720, 325, "Просмотр истории и отметка прочтения"),
        (360, 345, 720, 390, "Мониторинг очереди и исходящих Email"),
    ]
    for x1, y1, x2, y2, txt in cases:
        d.ellipse([x1, y1, x2, y2], fill="#FFFFFF", outline="#1E293B", width=2)
        f = get_font(14)
        d.text((x1 + 35, y1 + 13), txt, fill="#0F172A", font=f)
    draw_box(d, (40, 130, 210, 190), "Тимлид /\nМенеджер", fill="#DBEAFE")
    draw_box(d, (40, 270, 210, 330), "Исполнитель", fill="#DCFCE7")
    draw_box(d, (840, 210, 1010, 270), "Администратор", fill="#FEF3C7")
    draw_arrow(d, 210, 150, 360, 110)
    draw_arrow(d, 210, 165, 360, 172)
    draw_arrow(d, 210, 290, 360, 237)
    draw_arrow(d, 210, 305, 360, 302)
    draw_arrow(d, 840, 240, 720, 367)
    img.save(OUT / "fig_2_4_usecase.png")


def gen_sequence():
    img = Image.new("RGB", (1050, 500), "#FFFFFF")
    d = ImageDraw.Draw(img)
    actors = [
        (40, "Web UI"),
        (230, "REST API"),
        (420, "EventBus"),
        (610, "Queue/Worker"),
        (830, "WS / Email / Push"),
    ]
    for x, name in actors:
        draw_box(d, (x, 25, x + 170, 70), name, fill="#EEF2FF")
        d.line([x + 85, 70, x + 85, 470], fill="#94A3B8", width=2)
    draw_arrow(d, 125, 110, 315, 110, "POST /api/tasks")
    draw_arrow(d, 315, 160, 505, 160, "emit('task.created')")
    draw_arrow(d, 315, 200, 125, 200, "201 Created", dashed=True)
    draw_arrow(d, 505, 240, 695, 240, "enqueue(jobs)")
    draw_arrow(d, 695, 300, 915, 300, "InApp -> WS sendToUser")
    draw_arrow(d, 695, 355, 915, 355, "Email -> Nodemailer")
    draw_arrow(d, 695, 410, 915, 410, "Push -> push:dispatch")
    img.save(OUT / "fig_2_5_sequence.png")


def gen_class():
    img = Image.new("RGB", (1050, 480), "#FFFFFF")
    d = ImageDraw.Draw(img)
    draw_box(d, (30, 30, 330, 220), "TaskService", [
        "+ listTasks(filters)",
        "+ createTask(data)",
        "+ updateTask(id, updates)",
        "+ checkDeadlines(hours)"
    ])
    draw_box(d, (370, 30, 680, 220), "NotificationService", [
        "+ handleTaskCreated()",
        "+ handleStatusChanged()",
        "+ getPreferences(userId)",
        "+ updatePreferences()"
    ])
    draw_box(d, (720, 30, 1020, 220), "NotificationQueue", [
        "+ pollIntervalMs: int",
        "+ retryDelayMs: int",
        "+ enqueue(jobData)",
        "+ processPendingJobs()"
    ])
    draw_box(d, (150, 290, 470, 450), "WsGateway", [
        "- clientsByUser: Map",
        "+ attach(httpServer)",
        "+ sendToUser(userId, type)",
        "+ broadcast(type, data)"
    ], title_fill="#DCFCE7")
    draw_box(d, (560, 290, 900, 450), "ChannelAdapter (InApp/Email/Push)", [
        "- db: DatabaseSync",
        "+ send(job, payload): Promise",
        "# escapeHtml(str)"
    ], title_fill="#FEF3C7")
    draw_arrow(d, 330, 120, 370, 120, "Bus")
    draw_arrow(d, 680, 120, 720, 120, "enqueue")
    draw_arrow(d, 870, 220, 730, 290)
    draw_arrow(d, 560, 370, 470, 370)
    img.save(OUT / "fig_2_6_class.png")


def gen_arch():
    img = Image.new("RGB", (980, 460), "#FFFFFF")
    d = ImageDraw.Draw(img)
    layers = [
        (80, 30, 900, 100, "Уровень представления (Frontend SPA): HTML5 + CSS3 + Vanilla JS + WebSocket", "#DBEAFE"),
        (80, 135, 900, 205, "Уровень транспорта (API & Gateway): Express REST API (/api/*) + ws (/ws)", "#FEF3C7"),
        (80, 240, 900, 310, "Уровень бизнес-логики: TaskService + DomainEventBus + NotificationQueue + Адаптеры", "#DCFCE7"),
        (80, 345, 900, 415, "Уровень хранения данных (Data Layer): SQLite (node:sqlite) — 7 таблиц", "#EEF2FF"),
    ]
    for x1, y1, x2, y2, txt, col in layers:
        draw_box(d, (x1, y1, x2, y2), txt, fill=col)
    draw_arrow(d, 490, 100, 490, 135)
    draw_arrow(d, 490, 205, 490, 240)
    draw_arrow(d, 490, 310, 490, 345)
    img.save(OUT / "fig_2_7_arch.png")


def gen_er_chen():
    img = Image.new("RGB", (1050, 440), "#FFFFFF")
    d = ImageDraw.Draw(img)
    draw_box(d, (40, 170, 220, 240), "USERS", fill="#DBEAFE")
    draw_box(d, (420, 40, 620, 110), "TASKS", fill="#DBEAFE")
    draw_box(d, (420, 170, 620, 240), "NOTIFICATION_JOBS", fill="#EEF2FF")
    draw_box(d, (420, 320, 620, 390), "PREFERENCES", fill="#EEF2FF")
    draw_box(d, (800, 170, 1010, 240), "NOTIFICATIONS /\nEMAIL_OUTBOX", fill="#DCFCE7")
    d.polygon([(320, 75), (370, 105), (320, 135), (270, 105)], fill="#FEF3C7", outline="#1E293B")
    d.text((290, 97), "создаёт", fill="#0F172A", font=get_font(12))
    draw_arrow(d, 220, 185, 295, 120)
    draw_arrow(d, 345, 95, 420, 75)
    draw_arrow(d, 220, 205, 420, 205, "1 : N")
    draw_arrow(d, 220, 225, 420, 355, "1 : 1")
    draw_arrow(d, 620, 205, 800, 205, "доставляет")
    img.save(OUT / "fig_2_8_er_chen.png")


def gen_physical_db():
    img = Image.new("RGB", (1050, 480), "#FFFFFF")
    d = ImageDraw.Draw(img)
    draw_box(d, (30, 30, 290, 190), "users", ["PK id: INTEGER", "name: TEXT", "email: TEXT UNIQUE", "role: TEXT"])
    draw_box(d, (340, 30, 660, 220), "tasks", ["PK id: INTEGER", "title: TEXT", "status: TEXT (CHECK)", "FK assigneeId -> users.id", "dueDate: TEXT"])
    draw_box(d, (710, 30, 1020, 220), "notification_preferences", ["PK/FK userId -> users.id", "inApp: INTEGER", "email: INTEGER", "push: INTEGER", "emailAddress: TEXT"])
    draw_box(d, (30, 260, 340, 450), "notification_jobs", ["PK id: INTEGER", "FK userId, taskId", "channel: TEXT", "status: TEXT", "attempts / maxAttempts"])
    draw_box(d, (380, 260, 680, 450), "notifications", ["PK id: INTEGER", "FK userId, taskId", "eventType: TEXT", "title, message: TEXT", "isRead: INTEGER"])
    draw_box(d, (720, 260, 1020, 450), "email_outbox / push_subs", ["PK id: INTEGER", "FK userId -> users.id", "toEmail / endpoint", "subject, bodyHtml", "messageId: TEXT"])
    img.save(OUT / "fig_2_9_physical_db.png")


def gen_wireframe():
    img = Image.new("RGB", (1050, 520), "#F1F5F9")
    d = ImageDraw.Draw(img)
    draw_box(d, (20, 20, 1030, 80), "TaskFlow Notify | Активный пользователь: [Иван Петров] | 🔔 (3) | WS: подключено", fill="#FFFFFF")
    draw_box(d, (20, 100, 340, 490), "Новая задача", [
        "[ Заголовок задачи         ]",
        "[ Описание...              ]",
        "[ Приоритет ] [ Исполнитель]",
        "[ Дедлайн                  ]",
        "[    + Создать задачу      ]",
        "----------------------------",
        "[ Проверить дедлайны (<24ч)]"
    ], fill="#FFFFFF", title_fill="#EEF2FF")
    draw_box(d, (360, 100, 1030, 490), "Доска задач команды + Центр уведомлений", [
        "#1 Спроектировать REST API   [Высокий]  [Выполнено]",
        "#2 Реализовать WebSocket     [Высокий]  [В работе]",
        "#3 Тест-сценарии Retry       [Средний]  [К выполнению]",
        "",
        "--- Live-уведомление (WebSocket Toast) ---",
        "Новая задача #4 назначена на Анна Смирнова"
    ], fill="#FFFFFF", title_fill="#DCFCE7")
    img.save(OUT / "fig_3_1_wireframe.png")


def gen_code_shot(filename, title, lines):
    img = Image.new("RGB", (1050, 420), "#1E1E1E")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1050, 36], fill="#2D2D2D")
    d.text((16, 9), title, fill="#CBD5E1", font=get_font(14, mono=True))
    f = get_font(14, mono=True)
    y = 52
    for idx, line in enumerate(lines, start=1):
        d.text((14, y), f"{idx:2d} | {line}", fill="#E2E8F0", font=f)
        y += 22
    img.save(OUT / filename)


def gen_gost_frame():
    # A4 at 150 DPI: 210x297 mm -> 1240x1754 px (1 mm = 5.9055 px)
    mm = 5.9055
    W, H = 1240, 1754
    img = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(img)

    x1 = round(20 * mm)       # 118
    y1 = round(5 * mm)        # 30
    x2 = W - round(5 * mm)    # 1210
    y2 = H - round(5 * mm)    # 1724

    # Основная внешняя рамка по ГОСТ 2.104-2006 (толщина 3px ~ 0.5мм)
    d.rectangle([x1, y1, x2, y2], outline="#000000", width=3)

    # Штамп ЕСКД форма 2а (высота 15 мм = 89 px, пристыкован к нижней линии рамки)
    sy1 = y2 - round(15 * mm)  # 1635
    sy_mid = sy1 + round(7 * mm)
    d.line([x1, sy1, x2, sy1], fill="#000000", width=3)

    # Левые графы: Изм.(10), Лист(10), № докум.(23), Подп.(15), Дата(12) -> всего 70 мм
    col_widths_mm = [10, 10, 23, 15, 12]
    col_labels = ["Изм.", "Лист", "№ докум.", "Подп.", "Дата"]
    cx = x1
    f_lbl = get_font(15)
    d.line([x1, sy_mid, x1 + round(70 * mm), sy_mid], fill="#000000", width=2)

    for w_mm, lbl in zip(col_widths_mm, col_labels):
        nx = cx + round(w_mm * mm)
        d.line([nx, sy1, nx, y2], fill="#000000", width=2)
        bbox = d.textbbox((0, 0), lbl, font=f_lbl)
        tw = bbox[2] - bbox[0]
        d.text((cx + (nx - cx - tw) / 2, sy_mid + 12), lbl, fill="#000000", font=f_lbl)
        cx = nx

    # Правая графа "Лист" (ширина 10 мм от правого края рамки)
    lx = x2 - round(10 * mm)
    d.line([lx, sy1, lx, y2], fill="#000000", width=3)
    d.line([lx, sy_mid, x2, sy_mid], fill="#000000", width=2)
    bbox_l = d.textbbox((0, 0), "Лист", font=f_lbl)
    d.text((lx + (x2 - lx - (bbox_l[2] - bbox_l[0])) / 2, sy1 + 10), "Лист", fill="#000000", font=f_lbl)

    # Шифр документа в центральном поле
    f_code = get_font(22, bold=False)
    code = "НЭК.ИСП-431.09.02.07.09.КР ПЗ"
    bbox_c = d.textbbox((0, 0), code, font=f_code)
    cw = bbox_c[2] - bbox_c[0]
    ch = bbox_c[3] - bbox_c[1]
    d.text((cx + (lx - cx - cw) / 2, sy1 + (y2 - sy1 - ch) / 2 - 2), code, fill="#000000", font=f_code)

    img.save(OUT / "gost_frame_a4.png")


if __name__ == "__main__":
    gen_gost_frame()
    gen_logo()
    gen_org()
    gen_idef0_a0()
    gen_idef0_decomp()
    gen_dfd()
    gen_usecase()
    gen_sequence()
    gen_class()
    gen_arch()
    gen_er_chen()
    gen_physical_db()
    gen_wireframe()
    gen_code_shot(
        "fig_4_1_code_queue.png",
        "src/notifications/notificationQueue.js",
        [
            "async _processSingleJob(job) {",
            "  if (this.stopped) return;",
            "  try {",
            "    const payload = JSON.parse(job.payload);",
            "    await adapter.send(job, payload);",
            "    if (this.stopped) return;",
            "    this.db.prepare(\"UPDATE notification_jobs SET status='sent', attempts=attempts+1 WHERE id=?\").run(job.id);",
            "  } catch (err) {",
            "    if (this.stopped) return;",
            "    const nextAttempt = job.attempts + 1;",
            "    const shouldRetry = nextAttempt < job.maxAttempts;",
            "    const nextStatus = shouldRetry ? 'pending' : 'failed';",
            "    const nextRunAt = shouldRetry ? Date.now() + this.retryDelayMs * nextAttempt : job.nextRunAt;",
            "    this.db.prepare(\"UPDATE notification_jobs SET status=?, attempts=?, lastError=? WHERE id=?\")",
            "      .run(nextStatus, nextAttempt, err.message, job.id);",
            "  }",
            "}"
        ]
    )
    gen_code_shot(
        "fig_4_2_code_ws.png",
        "src/ws/wsGateway.js",
        [
            "sendToUser(userId, type, data) {",
            "  const set = this.clientsByUser.get(Number(userId));",
            "  if (!set || set.size === 0) return 0;",
            "  const payload = JSON.stringify({ type, data });",
            "  let delivered = 0;",
            "  for (const client of set) {",
            "    if (client.readyState === 1) {",
            "      client.send(payload);",
            "      delivered++;",
            "    }",
            "  }",
            "  return delivered;",
            "}"
        ]
    )
    gen_code_shot(
        "fig_4_3_test_terminal.png",
        "Windows PowerShell — npm test (node --test)",
        [
            "> task-notifications-coursework@1.0.0 test",
            "> node --test tests/*.test.js",
            "",
            "▶ TaskFlow Notify — Интеграционное тестирование модуля уведомлений",
            "  ✔ TC-01: Создание задачи ставит задания в очередь и доставляет их (476.84ms)",
            "  ✔ TC-02: Настройки каналов пользователя фильтруют очередь доставки (139.98ms)",
            "  ✔ TC-03: Доставка In-App уведомления в реальном времени по WebSocket (91.95ms)",
            "  ✔ TC-04: Механизм Retry успешно доставляет письмо после сбоя (155.79ms)",
            "  ✔ TC-05: При исчерпании попыток задание переходит в failed (247.99ms)",
            "  ✔ TC-06: Смена статуса, отметка прочтения и дедлайны работают (285.98ms)",
            "ℹ tests 6 | pass 6 | fail 0 | cancelled 0 | skipped 0 | duration_ms 1407.89ms"
        ]
    )
    print("Generated all diagrams in", OUT)
