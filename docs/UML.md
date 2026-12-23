# UML-диаграммы системы

## 1. Диаграмма компонентов (Component Diagram)

Отражает архитектуру таск-менеджера, точки интеграции и внутреннее устройство модуля уведомлений.

```mermaid
flowchart LR
    subgraph Client["Веб-клиент (Browser SPA)"]
        UI["Task Manager UI"]
        Bell["Notification Center UI"]
        WSClient["WebSocket Client"]
        PushAPI["Web Notifications / Push API"]
    end

    subgraph Server["Backend (Node.js + Express)"]
        REST["REST API Router (/api/*)"]
        WSGateway["WebSocket Gateway (/ws)"]
        TaskService["Task Service"]
        EventBus["Domain Event Bus"]

        subgraph NotifyModule["Модуль уведомлений"]
            PrefService["Preferences Service"]
            Queue["Notification Queue (Producer-Consumer)"]
            Worker["Async Delivery Worker + Retry"]
            InAppAdapter["In-App Adapter (WS)"]
            EmailAdapter["Email Adapter (Nodemailer / Outbox)"]
            PushAdapter["Web Push Adapter"]
        end

        DB[("SQLite Database")]
    end

    UI -->|HTTP/JSON| REST
    Bell -->|HTTP/JSON| REST
    WSClient <-->|WS| WSGateway
    PushAPI -.->|Browser Alert| Bell

    REST --> TaskService
    REST --> PrefService
    TaskService -->|CRUD| DB
    TaskService -->|emit event| EventBus

    EventBus -->|subscribe| NotifyModule
    NotifyModule -->|check channels| PrefService
    PrefService -->|read/write| DB
    NotifyModule -->|enqueue jobs| Queue
    Queue -->|persist jobs| DB
    Worker -->|poll / process| Queue
    Worker --> InAppAdapter
    Worker --> EmailAdapter
    Worker --> PushAdapter

    InAppAdapter -->|save & push| DB
    InAppAdapter -->|send| WSGateway
    EmailAdapter -->|save / SMTP| DB
    PushAdapter -->|trigger via WS/Payload| WSGateway
```

---

## 2. Диаграмма последовательностей: Создание/назначение задачи и доставка уведомлений

```mermaid
sequenceDiagram
    actor UserA as Пользователь А (Создатель)
    participant UI as Web UI
    participant API as REST API / TaskService
    participant Bus as EventBus
    participant Queue as NotificationQueue
    participant Worker as DeliveryWorker
    participant DB as SQLite
    participant WS as WebSocket Gateway
    participant Email as Email Adapter
    actor UserB as Пользователь Б (Исполнитель)

    UserA->>UI: Создаёт задачу и назначает на UserB
    UI->>API: POST /api/tasks
    API->>DB: INSERT INTO tasks (...)
    DB-->>API: task (id)
    API->>Bus: emit("task.assigned", { task, actor })
    API-->>UI: 201 Created (ответ без ожидания отправки)

    Bus->>Queue: enqueue(userId=UserB, channels=[in_app, email, push])
    Queue->>DB: INSERT INTO notification_jobs (status='pending')

    loop Асинхронная обработка очереди
        Worker->>DB: SELECT pending jobs
        Worker->>DB: UPDATE status='processing'

        par Канал In-App (WebSocket)
            Worker->>DB: INSERT INTO notifications
            Worker->>WS: sendToUser(UserB, "notification:new")
            WS-->>UserB: Мгновенное уведомление в интерфейсе
        and Канал Email
            Worker->>Email: sendMail(UserB.email, subject, html)
            Email->>DB: INSERT INTO email_outbox
        and Канал Web Push
            Worker->>WS: sendToUser(UserB, "push:dispatch")
            WS-->>UserB: Браузерное Push-уведомление
        end

        Worker->>DB: UPDATE notification_jobs SET status='sent'
    end
```

---

## 3. Диаграмма последовательностей: Отказ канала и механизм повторных попыток (Retry)

```mermaid
sequenceDiagram
    participant Queue as NotificationQueue
    participant Worker as DeliveryWorker
    participant Email as Email Adapter
    participant DB as SQLite

    Worker->>DB: Взять job (attempts=0, maxAttempts=3)
    Worker->>Email: sendMail(...)
    Email-->>Worker: Error: SMTP connection timeout
    Worker->>Worker: attempts++ (1 < 3)
    Worker->>DB: UPDATE status='pending', attempts=1, nextRunAt=+delay, lastError='...'

    Note over Worker,DB: После истечения задержки retry

    Worker->>DB: Взять job (attempts=1)
    Worker->>Email: sendMail(...)
    alt Успешная отправка
        Email-->>Worker: OK (messageId)
        Worker->>DB: UPDATE status='sent'
    else Повторные сбои (attempts == 3)
        Email-->>Worker: Error
        Worker->>DB: UPDATE status='failed', lastError='Max retries exceeded'
    end
```
