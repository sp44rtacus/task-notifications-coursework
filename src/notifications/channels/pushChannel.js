class PushChannel {
  constructor(db, wsGateway) {
    this.db = db;
    this.wsGateway = wsGateway;
  }

  async send(job, payload) {
    const subs = this.db
      .prepare('SELECT id, endpoint FROM push_subscriptions WHERE userId = ?')
      .all(job.userId);

    const pushPayload = {
      title: payload.title,
      body: payload.message,
      taskId: job.taskId,
      eventType: job.eventType,
      subscriptionsCount: subs.length,
      timestamp: new Date().toISOString()
    };

    this.wsGateway.sendToUser(job.userId, 'push:dispatch', pushPayload);
    return { dispatchedToTabs: true, subscriptionsCount: subs.length };
  }
}

module.exports = { PushChannel };
