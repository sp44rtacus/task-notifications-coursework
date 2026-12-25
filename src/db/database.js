const { DatabaseSync } = require('node:sqlite');
const path = require('node:path');

/**
 * Создаёт и инициализирует подключение к SQLite.
 * @param {string} dbPath Путь к файлу БД или ':memory:' для тестов.
 * @returns {DatabaseSync}
 */
function createDatabase(dbPath = path.join(__dirname, '..', '..', 'taskflow.db')) {
  const db = new DatabaseSync(dbPath);
  db.exec('PRAGMA foreign_keys = ON;');

  db.exec(`
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      email TEXT NOT NULL UNIQUE,
      role TEXT NOT NULL,
      avatarColor TEXT NOT NULL DEFAULT '#4f46e5'
    );

    CREATE TABLE IF NOT EXISTS tasks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL,
      description TEXT NOT NULL DEFAULT '',
      status TEXT NOT NULL DEFAULT 'todo' CHECK (status IN ('todo', 'in_progress', 'done')),
      priority TEXT NOT NULL DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high')),
      assigneeId INTEGER REFERENCES users(id) ON DELETE SET NULL,
      creatorId INTEGER REFERENCES users(id) ON DELETE SET NULL,
      dueDate TEXT,
      deadlineNotified INTEGER NOT NULL DEFAULT 0,
      createdAt TEXT NOT NULL,
      updatedAt TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS notification_preferences (
      userId INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
      inApp INTEGER NOT NULL DEFAULT 1,
      email INTEGER NOT NULL DEFAULT 1,
      push INTEGER NOT NULL DEFAULT 1,
      onAssign INTEGER NOT NULL DEFAULT 1,
      onStatus INTEGER NOT NULL DEFAULT 1,
      onDeadline INTEGER NOT NULL DEFAULT 1,
      emailAddress TEXT NOT NULL,
      updatedAt TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS notifications (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      userId INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      taskId INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
      eventType TEXT NOT NULL,
      title TEXT NOT NULL,
      message TEXT NOT NULL,
      isRead INTEGER NOT NULL DEFAULT 0,
      createdAt TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS notification_jobs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      userId INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      taskId INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
      eventType TEXT NOT NULL,
      channel TEXT NOT NULL CHECK (channel IN ('in_app', 'email', 'push')),
      payload TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'sent', 'failed')),
      attempts INTEGER NOT NULL DEFAULT 0,
      maxAttempts INTEGER NOT NULL DEFAULT 3,
      lastError TEXT,
      nextRunAt INTEGER NOT NULL,
      createdAt TEXT NOT NULL,
      updatedAt TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS push_subscriptions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      userId INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      endpoint TEXT NOT NULL,
      userAgent TEXT NOT NULL DEFAULT '',
      createdAt TEXT NOT NULL,
      UNIQUE(userId, endpoint)
    );

    CREATE TABLE IF NOT EXISTS email_outbox (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      userId INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      toEmail TEXT NOT NULL,
      subject TEXT NOT NULL,
      bodyText TEXT NOT NULL,
      bodyHtml TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'sent',
      messageId TEXT NOT NULL,
      createdAt TEXT NOT NULL
    );
  `);

  migrateSchema(db);
  seedInitialData(db);
  return db;
}

function migrateSchema(db) {
  const cols = db.prepare('PRAGMA table_info(notification_preferences)').all().map((c) => c.name);
  for (const col of ['onAssign', 'onStatus', 'onDeadline']) {
    if (!cols.includes(col)) {
      db.exec(`ALTER TABLE notification_preferences ADD COLUMN ${col} INTEGER NOT NULL DEFAULT 1;`);
    }
  }
}

function seedInitialData(db) {
  const countRow = db.prepare('SELECT COUNT(*) AS cnt FROM users').get();
  if (countRow.cnt > 0) return;

  const now = new Date().toISOString();
  const insertUser = db.prepare(
    'INSERT INTO users (name, email, role, avatarColor) VALUES (?, ?, ?, ?)'
  );
  const insertPref = db.prepare(
    'INSERT INTO notification_preferences (userId, inApp, email, push, emailAddress, updatedAt) VALUES (?, 1, 1, 1, ?, ?)'
  );

  const users = [
    ['Иван Петров', 'ivan.petrov@taskflow.local', 'Team Lead', '#4f46e5'],
    ['Анна Смирнова', 'anna.smirnova@taskflow.local', 'Backend Developer', '#0891b2'],
    ['Дмитрий Козлов', 'dmitry.kozlov@taskflow.local', 'Frontend Developer', '#059669']
  ];

  for (const [name, email, role, color] of users) {
    const res = insertUser.run(name, email, role, color);
    insertPref.run(res.lastInsertRowid, email, now);
  }

  const tomorrow = new Date(Date.now() + 12 * 3600 * 1000).toISOString();
  const nextWeek = new Date(Date.now() + 5 * 24 * 3600 * 1000).toISOString();

  const insertTask = db.prepare(`
    INSERT INTO tasks (title, description, status, priority, assigneeId, creatorId, dueDate, createdAt, updatedAt)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);

  insertTask.run(
    'Спроектировать REST API модуля уведомлений',
    'Описать эндпоинты для настроек каналов, истории уведомлений и очереди сообщений.',
    'done',
    'high',
    2,
    1,
    nextWeek,
    now,
    now
  );
  insertTask.run(
    'Реализовать WebSocket-шлюз доставки In-App',
    'Обеспечить мгновенную доставку уведомлений в браузер без перезагрузки страницы.',
    'in_progress',
    'high',
    3,
    1,
    tomorrow,
    now,
    now
  );
  insertTask.run(
    'Подготовить тестовые сценарии для проверки retry',
    'Проверить повторную отправку при временном сбое SMTP-сервера.',
    'todo',
    'medium',
    2,
    1,
    nextWeek,
    now,
    now
  );
}

module.exports = { createDatabase };
