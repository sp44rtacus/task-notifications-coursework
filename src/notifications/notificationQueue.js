class NotificationQueue {
  constructor(db, channels, options = {}) {
    this.db = db;
    this.channels = channels;
    this.wsGateway = options.wsGateway || null;
    this.pollIntervalMs = options.pollIntervalMs || 250;
    this.retryDelayMs = options.retryDelayMs || 500;
    this.timer = null;
    this.isProcessing = false;
    this.stopped = false;
  }

  enqueue({ userId, taskId = null, eventType, channel, payload, maxAttempts = 3 }) {
    const nowIso = new Date().toISOString();
    const nowMs = Date.now();
    const res = this.db
      .prepare(
        `INSERT INTO notification_jobs
         (userId, taskId, eventType, channel, payload, status, attempts, maxAttempts, nextRunAt, createdAt, updatedAt)
         VALUES (?, ?, ?, ?, ?, 'pending', 0, ?, ?, ?, ?)`
      )
      .run(
        userId,
        taskId,
        eventType,
        channel,
        JSON.stringify(payload),
        maxAttempts,
        nowMs,
        nowIso,
        nowIso
      );

    const job = this.db
      .prepare('SELECT * FROM notification_jobs WHERE id = ?')
      .get(res.lastInsertRowid);

    this._notifyQueueUpdate();
    return job;
  }

  start() {
    this.stopped = false;
    if (this.timer) return;
    this.timer = setInterval(() => {
      this.processPendingJobs().catch((err) => {
        if (!this.stopped) {
          console.error('[NotificationQueue] Worker error:', err);
        }
      });
    }, this.pollIntervalMs);
    if (typeof this.timer.unref === 'function') {
      this.timer.unref();
    }
  }

  stop() {
    this.stopped = true;
    if (this.timer) {
      clearInterval(this.timer);
      this.timer = null;
    }
  }

  async processPendingJobs() {
    if (this.isProcessing || this.stopped) return 0;
    this.isProcessing = true;
    let processed = 0;

    try {
      const nowMs = Date.now();
      const jobs = this.db
        .prepare(
          `SELECT * FROM notification_jobs
           WHERE status = 'pending' AND nextRunAt <= ?
           ORDER BY id ASC
           LIMIT 20`
        )
        .all(nowMs);

      for (const job of jobs) {
        if (this.stopped) break;
        await this._processSingleJob(job);
        processed++;
      }

      if (processed > 0 && !this.stopped) {
        this._notifyQueueUpdate();
      }
    } catch (err) {
      if (!this.stopped) throw err;
    } finally {
      this.isProcessing = false;
    }

    return processed;
  }

  async _processSingleJob(job) {
    if (this.stopped) return;
    const nowIso = new Date().toISOString();
    this.db
      .prepare(`UPDATE notification_jobs SET status = 'processing', updatedAt = ? WHERE id = ?`)
      .run(nowIso, job.id);

    const adapter = this.channels[job.channel];
    if (!adapter) {
      if (this.stopped) return;
      this.db
        .prepare(
          `UPDATE notification_jobs
           SET status = 'failed', attempts = attempts + 1, lastError = ?, updatedAt = ?
           WHERE id = ?`
        )
        .run(`Unknown channel: ${job.channel}`, new Date().toISOString(), job.id);
      return;
    }

    try {
      const payload = JSON.parse(job.payload);
      await adapter.send(job, payload);
      if (this.stopped) return;

      this.db
        .prepare(
          `UPDATE notification_jobs
           SET status = 'sent', attempts = attempts + 1, lastError = NULL, updatedAt = ?
           WHERE id = ?`
        )
        .run(new Date().toISOString(), job.id);
    } catch (err) {
      if (this.stopped) return;
      const nextAttempt = job.attempts + 1;
      const shouldRetry = nextAttempt < job.maxAttempts;
      const nextStatus = shouldRetry ? 'pending' : 'failed';
      const nextRunAt = shouldRetry ? Date.now() + this.retryDelayMs * nextAttempt : job.nextRunAt;

      this.db
        .prepare(
          `UPDATE notification_jobs
           SET status = ?, attempts = ?, lastError = ?, nextRunAt = ?, updatedAt = ?
           WHERE id = ?`
        )
        .run(
          nextStatus,
          nextAttempt,
          err.message || 'Delivery error',
          nextRunAt,
          new Date().toISOString(),
          job.id
        );
    }
  }

  retryJob(jobId) {
    const job = this.db
      .prepare('SELECT * FROM notification_jobs WHERE id = ?')
      .get(Number(jobId));
    if (!job) return null;
    if (job.status !== 'failed') {
      const err = new Error('Повторная отправка доступна только для заданий со статусом failed');
      err.status = 400;
      throw err;
    }

    const nowIso = new Date().toISOString();
    const nowMs = Date.now();
    this.db
      .prepare(
        `UPDATE notification_jobs
         SET status = 'pending', attempts = 0, lastError = NULL, nextRunAt = ?, updatedAt = ?
         WHERE id = ?`
      )
      .run(nowMs, nowIso, job.id);

    this._notifyQueueUpdate();
    return this.db.prepare('SELECT * FROM notification_jobs WHERE id = ?').get(job.id);
  }

  _notifyQueueUpdate() {
    if (this.wsGateway) {
      this.wsGateway.broadcast('queue:updated', { timestamp: new Date().toISOString() });
    }
  }
}

module.exports = { NotificationQueue };
