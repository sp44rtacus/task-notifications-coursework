const express = require('express');

function createApiRouter({ db, taskService, notificationService, queue, wsGateway }) {
  const router = express.Router();

  router.get('/health', (_req, res) => {
    res.json({ ok: true, timestamp: new Date().toISOString() });
  });

  // Users
  router.get('/users', (_req, res) => {
    const users = db.prepare('SELECT * FROM users ORDER BY id ASC').all();
    res.json(users);
  });

  // Tasks
  router.get('/tasks', (req, res) => {
    const tasks = taskService.listTasks({
      status: req.query.status || undefined,
      assigneeId: req.query.assigneeId || undefined,
      search: req.query.search || undefined
    });
    res.json(tasks);
  });

  router.post('/tasks', (req, res, next) => {
    try {
      const task = taskService.createTask(req.body || {});
      res.status(201).json(task);
    } catch (err) {
      next(err);
    }
  });

  router.patch('/tasks/:id', (req, res, next) => {
    try {
      const updated = taskService.updateTask(req.params.id, req.body || {});
      if (!updated) {
        return res.status(404).json({ error: 'Задача не найдена' });
      }
      res.json(updated);
    } catch (err) {
      next(err);
    }
  });

  router.delete('/tasks/:id', (req, res) => {
    const deleted = taskService.deleteTask(req.params.id);
    if (!deleted) {
      return res.status(404).json({ error: 'Задача не найдена' });
    }
    res.json({ deleted: true });
  });

  router.post('/tasks/check-deadlines', (req, res) => {
    const hours = Number(req.body?.withinHours || 24);
    const count = taskService.checkDeadlines(hours);
    res.json({ notifiedTasks: count });
  });

  // Notifications (In-App history)
  router.get('/notifications', (req, res) => {
    const userId = Number(req.query.userId);
    if (!userId) {
      return res.status(400).json({ error: 'Параметр userId обязателен' });
    }
    const items = db
      .prepare('SELECT * FROM notifications WHERE userId = ? ORDER BY id DESC LIMIT 50')
      .all(userId);
    const unreadCount = db
      .prepare('SELECT COUNT(*) AS cnt FROM notifications WHERE userId = ? AND isRead = 0')
      .get(userId).cnt;

    res.json({ items, unreadCount });
  });

  router.patch('/notifications/:id/read', (req, res) => {
    const id = Number(req.params.id);
    const existing = db.prepare('SELECT * FROM notifications WHERE id = ?').get(id);
    if (!existing) {
      return res.status(404).json({ error: 'Уведомление не найдено' });
    }
    db.prepare('UPDATE notifications SET isRead = 1 WHERE id = ?').run(id);
    wsGateway.sendToUser(existing.userId, 'notification:read', { id });
    res.json({ id, isRead: 1 });
  });

  router.post('/notifications/read-all', (req, res) => {
    const userId = Number(req.body?.userId);
    if (!userId) {
      return res.status(400).json({ error: 'userId обязателен' });
    }
    db.prepare('UPDATE notifications SET isRead = 1 WHERE userId = ?').run(userId);
    wsGateway.sendToUser(userId, 'notification:read', { all: true });
    res.json({ ok: true });
  });

  // Preferences
  router.get('/preferences/:userId', (req, res) => {
    const prefs = notificationService.getPreferences(req.params.userId);
    if (!prefs) {
      return res.status(404).json({ error: 'Настройки пользователя не найдены' });
    }
    res.json(prefs);
  });

  router.put('/preferences/:userId', (req, res, next) => {
    try {
      const updated = notificationService.updatePreferences(req.params.userId, req.body || {});
      if (!updated) {
        return res.status(404).json({ error: 'Настройки пользователя не найдены' });
      }
      res.json(updated);
    } catch (err) {
      next(err);
    }
  });

  // Push Subscriptions
  router.post('/push/subscribe', (req, res) => {
    const { userId, endpoint, userAgent = '' } = req.body || {};
    if (!userId || !endpoint) {
      return res.status(400).json({ error: 'userId и endpoint обязательны' });
    }
    const now = new Date().toISOString();
    db.prepare(
      `INSERT INTO push_subscriptions (userId, endpoint, userAgent, createdAt)
       VALUES (?, ?, ?, ?)
       ON CONFLICT(userId, endpoint) DO NOTHING`
    ).run(Number(userId), String(endpoint), String(userAgent), now);

    res.status(201).json({ subscribed: true });
  });

  // Queue Monitor & Email Outbox (для демонстрации и отладки)
  router.get('/queue/jobs', (_req, res) => {
    const jobs = db
      .prepare('SELECT * FROM notification_jobs ORDER BY id DESC LIMIT 100')
      .all();
    res.json(jobs);
  });

  router.post('/queue/jobs/:id/retry', (req, res, next) => {
    try {
      const job = queue.retryJob(req.params.id);
      if (!job) {
        return res.status(404).json({ error: 'Задание не найдено' });
      }
      res.json(job);
    } catch (err) {
      next(err);
    }
  });

  router.get('/emails', (_req, res) => {
    const emails = db
      .prepare('SELECT * FROM email_outbox ORDER BY id DESC LIMIT 50')
      .all();
    res.json(emails);
  });

  return router;
}

module.exports = { createApiRouter };
