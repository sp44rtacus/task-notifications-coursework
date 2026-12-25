const STATUS_LABELS = {
  todo: 'К выполнению',
  in_progress: 'В работе',
  done: 'Выполнено'
};

class NotificationService {
  constructor(db, eventBus, queue) {
    this.db = db;
    this.eventBus = eventBus;
    this.queue = queue;
    this._bindEvents();
  }

  _bindEvents() {
    this.eventBus.on('task.created', (data) => this.handleTaskCreated(data));
    this.eventBus.on('task.assigned', (data) => this.handleTaskAssigned(data));
    this.eventBus.on('task.status_changed', (data) => this.handleStatusChanged(data));
    this.eventBus.on('task.deadline_soon', (data) => this.handleDeadlineSoon(data));
  }

  handleTaskCreated({ task, actorName }) {
    if (!task.assigneeId) return;
    this._dispatchToUser(task.assigneeId, {
      taskId: task.id,
      eventType: 'task.created',
      title: `Новая задача #${task.id}: ${task.title}`,
      message: `${actorName || 'Система'} создал(а) задачу и назначил(а) вас исполнителем.`
    });
  }

  handleTaskAssigned({ task, actorName }) {
    if (!task.assigneeId) return;
    this._dispatchToUser(task.assigneeId, {
      taskId: task.id,
      eventType: 'task.assigned',
      title: `Назначение на задачу #${task.id}`,
      message: `${actorName || 'Система'} назначил(а) вам задачу «${task.title}».`
    });
  }

  handleStatusChanged({ task, oldStatus, newStatus, actorName }) {
    const recipients = new Set();
    if (task.assigneeId) recipients.add(task.assigneeId);
    if (task.creatorId) recipients.add(task.creatorId);

    const oldLabel = STATUS_LABELS[oldStatus] || oldStatus;
    const newLabel = STATUS_LABELS[newStatus] || newStatus;

    for (const userId of recipients) {
      this._dispatchToUser(userId, {
        taskId: task.id,
        eventType: 'task.status_changed',
        title: `Статус задачи #${task.id} изменён`,
        message: `${actorName || 'Пользователь'} перевёл(а) «${task.title}» из «${oldLabel}» в «${newLabel}».`
      });
    }
  }

  handleDeadlineSoon({ task }) {
    if (!task.assigneeId) return;
    this._dispatchToUser(task.assigneeId, {
      taskId: task.id,
      eventType: 'task.deadline_soon',
      title: `Приближается дедлайн задачи #${task.id}`,
      message: `Срок выполнения задачи «${task.title}» истекает (${new Date(task.dueDate).toLocaleString('ru-RU')}).`
    });
  }

  _dispatchToUser(userId, { taskId, eventType, title, message }) {
    const prefs = this.getPreferences(userId);
    if (!prefs) return;

    if ((eventType === 'task.created' || eventType === 'task.assigned') && !prefs.onAssign) return;
    if (eventType === 'task.status_changed' && !prefs.onStatus) return;
    if (eventType === 'task.deadline_soon' && !prefs.onDeadline) return;

    const payload = {
      title,
      message,
      emailAddress: prefs.emailAddress
    };

    if (prefs.inApp) {
      this.queue.enqueue({ userId, taskId, eventType, channel: 'in_app', payload });
    }
    if (prefs.email) {
      this.queue.enqueue({ userId, taskId, eventType, channel: 'email', payload });
    }
    if (prefs.push) {
      this.queue.enqueue({ userId, taskId, eventType, channel: 'push', payload });
    }
  }

  getPreferences(userId) {
    return this.db
      .prepare('SELECT * FROM notification_preferences WHERE userId = ?')
      .get(Number(userId));
  }

  updatePreferences(userId, { inApp, email, push, onAssign, onStatus, onDeadline, emailAddress }) {
    const existing = this.getPreferences(userId);
    if (!existing) return null;

    let nextEmail = existing.emailAddress;
    if (emailAddress !== undefined) {
      nextEmail = String(emailAddress).trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(nextEmail)) {
        const err = new Error('Некорректный формат Email-адреса');
        err.status = 400;
        throw err;
      }
    }

    const now = new Date().toISOString();
    this.db
      .prepare(
        `UPDATE notification_preferences
         SET inApp = ?, email = ?, push = ?, onAssign = ?, onStatus = ?, onDeadline = ?, emailAddress = ?, updatedAt = ?
         WHERE userId = ?`
      )
      .run(
        inApp !== undefined ? (inApp ? 1 : 0) : existing.inApp,
        email !== undefined ? (email ? 1 : 0) : existing.email,
        push !== undefined ? (push ? 1 : 0) : existing.push,
        onAssign !== undefined ? (onAssign ? 1 : 0) : existing.onAssign,
        onStatus !== undefined ? (onStatus ? 1 : 0) : existing.onStatus,
        onDeadline !== undefined ? (onDeadline ? 1 : 0) : existing.onDeadline,
        nextEmail,
        now,
        Number(userId)
      );

    return this.getPreferences(userId);
  }
}

module.exports = { NotificationService };
