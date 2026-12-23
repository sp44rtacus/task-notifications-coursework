class InAppChannel {
  constructor(db, wsGateway) {
    this.db = db;
    this.wsGateway = wsGateway;
  }

  async send(job, payload) {
    const now = new Date().toISOString();
    const res = this.db
      .prepare(
        `INSERT INTO notifications (userId, taskId, eventType, title, message, isRead, createdAt)
         VALUES (?, ?, ?, ?, ?, 0, ?)`
      )
      .run(
        job.userId,
        job.taskId || null,
        job.eventType,
        payload.title,
        payload.message,
        now
      );

    const notification = this.db
      .prepare('SELECT * FROM notifications WHERE id = ?')
      .get(res.lastInsertRowid);

    this.wsGateway.sendToUser(job.userId, 'notification:new', notification);
    return { notificationId: notification.id };
  }
}

module.exports = { InAppChannel };
