const http = require('node:http');
const path = require('node:path');
const express = require('express');

const { createDatabase } = require('./db/database');
const { DomainEventBus } = require('./events/eventBus');
const { WsGateway } = require('./ws/wsGateway');
const { InAppChannel } = require('./notifications/channels/inAppChannel');
const { EmailChannel } = require('./notifications/channels/emailChannel');
const { PushChannel } = require('./notifications/channels/pushChannel');
const { NotificationQueue } = require('./notifications/notificationQueue');
const { NotificationService } = require('./notifications/notificationService');
const { TaskService } = require('./services/taskService');
const { createApiRouter } = require('./routes/api');

function createApp(options = {}) {
  const db = createDatabase(options.dbPath);
  const eventBus = new DomainEventBus();
  const wsGateway = new WsGateway();

  const channels = {
    in_app: new InAppChannel(db, wsGateway),
    email: new EmailChannel(db, { transporter: options.emailTransporter }),
    push: new PushChannel(db, wsGateway)
  };

  const queue = new NotificationQueue(db, channels, {
    wsGateway,
    pollIntervalMs: options.pollIntervalMs || 200,
    retryDelayMs: options.retryDelayMs || 400
  });

  const notificationService = new NotificationService(db, eventBus, queue);
  const taskService = new TaskService(db, eventBus);

  const app = express();
  app.use(express.json());
  app.use(express.static(path.join(__dirname, '..', 'public')));

  app.use('/api', createApiRouter({ db, taskService, notificationService, queue, wsGateway }));

  app.use((err, _req, res, _next) => {
    const status = err.status || 500;
    res.status(status).json({ error: err.message || 'Внутренняя ошибка сервера' });
  });

  const server = http.createServer(app);
  wsGateway.attach(server);
  queue.start();

  const deadlineTimer = setInterval(() => {
    try {
      taskService.checkDeadlines(24);
    } catch (err) {
      console.error('[DeadlineScheduler] Error:', err);
    }
  }, options.deadlineCheckIntervalMs || 60000);
  if (typeof deadlineTimer.unref === 'function') {
    deadlineTimer.unref();
  }

  return {
    app,
    server,
    db,
    eventBus,
    wsGateway,
    queue,
    notificationService,
    taskService,
    close() {
      clearInterval(deadlineTimer);
      queue.stop();
      wsGateway.close();
      server.close();
      db.close();
    }
  };
}

module.exports = { createApp };
