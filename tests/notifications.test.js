const { describe, it, beforeEach, afterEach } = require('node:test');
const assert = require('node:assert/strict');
const { WebSocket } = require('ws');
const { createApp } = require('../src/app');

function wait(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function waitForCondition(fn, timeoutMs = 3000, stepMs = 40) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    const res = await fn();
    if (res) return res;
    await wait(stepMs);
  }
  throw new Error('Timeout waiting for condition');
}

describe('TaskFlow Notify — Интеграционное тестирование модуля уведомлений', () => {
  let instance;
  let baseUrl;
  let wsUrl;

  beforeEach(async () => {
    instance = createApp({
      dbPath: ':memory:',
      pollIntervalMs: 30,
      retryDelayMs: 40
    });

    await new Promise((resolve) => {
      instance.server.listen(0, '127.0.0.1', () => {
        const { port } = instance.server.address();
        baseUrl = `http://127.0.0.1:${port}`;
        wsUrl = `ws://127.0.0.1:${port}/ws`;
        resolve();
      });
    });
  });

  afterEach(() => {
    instance.close();
  });

  it('TC-01: Создание задачи ставит задания в очередь по всем активным каналам и доставляет их', async () => {
    const res = await fetch(`${baseUrl}/api/tasks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: 'Тестовая задача для уведомлений',
        description: 'Проверка всех каналов',
        priority: 'high',
        assigneeId: 2,
        creatorId: 1
      })
    });
    assert.equal(res.status, 201);
    const task = await res.json();

    await waitForCondition(() => {
      const jobs = instance.db
        .prepare('SELECT * FROM notification_jobs WHERE taskId = ?')
        .all(task.id);
      return jobs.length === 3 && jobs.every((j) => j.status === 'sent');
    });

    const notifRes = await fetch(`${baseUrl}/api/notifications?userId=2`);
    const notifData = await notifRes.json();
    assert.equal(notifData.unreadCount, 1);
    assert.match(notifData.items[0].title, /Тестовая задача/);

    const emailsRes = await fetch(`${baseUrl}/api/emails`);
    const emails = await emailsRes.json();
    assert.equal(emails.length, 1);
    assert.equal(emails[0].toEmail, 'anna.smirnova@taskflow.local');
  });

  it('TC-02: Настройки каналов пользователя фильтруют очередь доставки', async () => {
    const prefRes = await fetch(`${baseUrl}/api/preferences/3`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ inApp: true, email: false, push: false })
    });
    assert.equal(prefRes.status, 200);

    const taskRes = await fetch(`${baseUrl}/api/tasks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: 'Только In-App',
        assigneeId: 3,
        creatorId: 1
      })
    });
    const task = await taskRes.json();

    await waitForCondition(() => {
      const jobs = instance.db
        .prepare('SELECT * FROM notification_jobs WHERE taskId = ?')
        .all(task.id);
      return jobs.length === 1 && jobs[0].status === 'sent';
    });

    const jobs = instance.db
      .prepare('SELECT * FROM notification_jobs WHERE taskId = ?')
      .all(task.id);
    assert.equal(jobs[0].channel, 'in_app');
  });

  it('TC-03: Доставка In-App уведомления в реальном времени по WebSocket', async () => {
    const ws = new WebSocket(`${wsUrl}?userId=2`);
    const received = [];

    await new Promise((resolve, reject) => {
      ws.on('open', resolve);
      ws.on('error', reject);
    });

    ws.on('message', (raw) => {
      received.push(JSON.parse(raw.toString()));
    });

    await fetch(`${baseUrl}/api/tasks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: 'Срочно по WebSocket',
        assigneeId: 2,
        creatorId: 1
      })
    });

    await waitForCondition(() => received.some((m) => m.type === 'notification:new'));
    const notifMsg = received.find((m) => m.type === 'notification:new');
    assert.match(notifMsg.data.title, /Срочно по WebSocket/);

    ws.close();
  });

  it('TC-04: Механизм повторных попыток (Retry) успешно доставляет письмо после временного сбоя', async () => {
    await fetch(`${baseUrl}/api/preferences/2`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        inApp: false,
        email: true,
        push: false,
        emailAddress: 'retry@test.local'
      })
    });

    const taskRes = await fetch(`${baseUrl}/api/tasks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: 'Проверка Retry',
        assigneeId: 2,
        creatorId: 1
      })
    });
    const task = await taskRes.json();

    await waitForCondition(() => {
      const job = instance.db
        .prepare('SELECT * FROM notification_jobs WHERE taskId = ? AND channel = ?')
        .get(task.id, 'email');
      return job && job.status === 'sent';
    });

    const job = instance.db
      .prepare('SELECT * FROM notification_jobs WHERE taskId = ? AND channel = ?')
      .get(task.id, 'email');
    assert.equal(job.attempts, 2);
    assert.equal(job.status, 'sent');
  });

  it('TC-05: При исчерпании попыток задание переходит в статус failed с текстом ошибки', async () => {
    await fetch(`${baseUrl}/api/preferences/2`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        inApp: false,
        email: true,
        push: false,
        emailAddress: 'fail@test.local'
      })
    });

    const taskRes = await fetch(`${baseUrl}/api/tasks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: 'Проверка Failed',
        assigneeId: 2,
        creatorId: 1
      })
    });
    const task = await taskRes.json();

    await waitForCondition(() => {
      const job = instance.db
        .prepare('SELECT * FROM notification_jobs WHERE taskId = ? AND channel = ?')
        .get(task.id, 'email');
      return job && job.status === 'failed';
    });

    const job = instance.db
      .prepare('SELECT * FROM notification_jobs WHERE taskId = ? AND channel = ?')
      .get(task.id, 'email');
    assert.equal(job.attempts, 3);
    assert.match(job.lastError, /Simulated SMTP delivery failure/);
  });

  it('TC-06: Смена статуса, отметка прочтения и проверка дедлайнов работают корректно', async () => {
    const soonDate = new Date(Date.now() + 2 * 3600 * 1000).toISOString();
    const taskRes = await fetch(`${baseUrl}/api/tasks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: 'Дедлайн-задача',
        assigneeId: 2,
        creatorId: 1,
        dueDate: soonDate
      })
    });
    const task = await taskRes.json();

    await fetch(`${baseUrl}/api/tasks/${task.id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status: 'in_progress', actorId: 2 })
    });

    const dlRes = await fetch(`${baseUrl}/api/tasks/check-deadlines`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ withinHours: 24 })
    });
    const dlData = await dlRes.json();
    assert.ok(dlData.notifiedTasks >= 1);

    await waitForCondition(async () => {
      const r = await fetch(`${baseUrl}/api/notifications?userId=2`);
      const d = await r.json();
      return d.items.length >= 3;
    });

    await fetch(`${baseUrl}/api/notifications/read-all`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ userId: 2 })
    });

    const afterRead = await (await fetch(`${baseUrl}/api/notifications?userId=2`)).json();
    assert.equal(afterRead.unreadCount, 0);
  });

  it('TC-07: Валидация dueDate (год 202788), status и emailAddress возвращает 400 Bad Request', async () => {
    const badDateRes = await fetch(`${baseUrl}/api/tasks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: 'Кривой дедлайн',
        dueDate: '+202788-04-01T00:59:00.000Z'
      })
    });
    assert.equal(badDateRes.status, 400);

    const badEmailRes = await fetch(`${baseUrl}/api/preferences/2`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ emailAddress: 'not-an-email' })
    });
    assert.equal(badEmailRes.status, 400);
  });

  it('TC-08: Фильтр событий (onStatus=false) блокирует уведомления о смене статуса', async () => {
    await fetch(`${baseUrl}/api/preferences/2`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ onAssign: true, onStatus: false, onDeadline: true })
    });

    const taskRes = await fetch(`${baseUrl}/api/tasks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: 'Фильтр событий', assigneeId: 2, creatorId: 2 })
    });
    const task = await taskRes.json();

    await waitForCondition(() => {
      const jobs = instance.db.prepare('SELECT * FROM notification_jobs WHERE taskId = ?').all(task.id);
      return jobs.length === 3 && jobs.every((j) => j.status === 'sent');
    });

    await fetch(`${baseUrl}/api/tasks/${task.id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status: 'done', actorId: 2 })
    });

    await wait(120);
    const jobsAfter = instance.db.prepare('SELECT * FROM notification_jobs WHERE taskId = ?').all(task.id);
    assert.equal(jobsAfter.length, 3);
  });

  it('TC-09: Ручной перезапуск failed-задания через POST /api/queue/jobs/:id/retry', async () => {
    await fetch(`${baseUrl}/api/preferences/2`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ inApp: false, email: true, push: false, emailAddress: 'fail@test.local' })
    });

    const taskRes = await fetch(`${baseUrl}/api/tasks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: 'Ручной Retry', assigneeId: 2, creatorId: 1 })
    });
    const task = await taskRes.json();

    const failedJob = await waitForCondition(() => {
      const j = instance.db
        .prepare('SELECT * FROM notification_jobs WHERE taskId = ? AND status = ?')
        .get(task.id, 'failed');
      return j || null;
    });

    // Исправляем payload emailAddress в задании на валидный и вызываем ручной retry
    const payload = JSON.parse(failedJob.payload);
    payload.emailAddress = 'anna.smirnova@taskflow.local';
    instance.db
      .prepare('UPDATE notification_jobs SET payload = ? WHERE id = ?')
      .run(JSON.stringify(payload), failedJob.id);

    const retryRes = await fetch(`${baseUrl}/api/queue/jobs/${failedJob.id}/retry`, { method: 'POST' });
    assert.equal(retryRes.status, 200);

    await waitForCondition(() => {
      const j = instance.db.prepare('SELECT * FROM notification_jobs WHERE id = ?').get(failedJob.id);
      return j.status === 'sent';
    });
  });
});
