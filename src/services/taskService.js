class TaskService {
  constructor(db, eventBus) {
    this.db = db;
    this.eventBus = eventBus;
  }

  listTasks({ status, assigneeId } = {}) {
    let sql = `
      SELECT t.*,
             u1.name AS assigneeName, u1.avatarColor AS assigneeColor,
             u2.name AS creatorName
      FROM tasks t
      LEFT JOIN users u1 ON u1.id = t.assigneeId
      LEFT JOIN users u2 ON u2.id = t.creatorId
      WHERE 1=1
    `;
    const params = [];

    if (status) {
      sql += ' AND t.status = ?';
      params.push(status);
    }
    if (assigneeId) {
      sql += ' AND t.assigneeId = ?';
      params.push(Number(assigneeId));
    }

    sql += ' ORDER BY t.id DESC';
    return this.db.prepare(sql).all(...params);
  }

  getTaskById(id) {
    return this.db
      .prepare(
        `SELECT t.*,
                u1.name AS assigneeName, u1.avatarColor AS assigneeColor,
                u2.name AS creatorName
         FROM tasks t
         LEFT JOIN users u1 ON u1.id = t.assigneeId
         LEFT JOIN users u2 ON u2.id = t.creatorId
         WHERE t.id = ?`
      )
      .get(Number(id));
  }

  createTask({ title, description = '', priority = 'medium', assigneeId = null, creatorId = 1, dueDate = null, actorId }) {
    if (!title || !String(title).trim()) {
      const err = new Error('Заголовок задачи обязателен');
      err.status = 400;
      throw err;
    }

    const now = new Date().toISOString();
    const res = this.db
      .prepare(
        `INSERT INTO tasks (title, description, status, priority, assigneeId, creatorId, dueDate, createdAt, updatedAt)
         VALUES (?, ?, 'todo', ?, ?, ?, ?, ?, ?)`
      )
      .run(
        String(title).trim(),
        String(description || '').trim(),
        priority,
        assigneeId ? Number(assigneeId) : null,
        creatorId ? Number(creatorId) : 1,
        dueDate || null,
        now,
        now
      );

    const task = this.getTaskById(res.lastInsertRowid);
    const actorName = this._getUserName(actorId || creatorId);
    this.eventBus.emit('task.created', { task, actorName });
    return task;
  }

  updateTask(id, updates = {}) {
    const existing = this.getTaskById(id);
    if (!existing) return null;

    const title = updates.title !== undefined ? String(updates.title).trim() : existing.title;
    const description = updates.description !== undefined ? String(updates.description).trim() : existing.description;
    const status = updates.status !== undefined ? updates.status : existing.status;
    const priority = updates.priority !== undefined ? updates.priority : existing.priority;
    const assigneeId = updates.assigneeId !== undefined
      ? (updates.assigneeId ? Number(updates.assigneeId) : null)
      : existing.assigneeId;
    const dueDate = updates.dueDate !== undefined ? updates.dueDate : existing.dueDate;

    const now = new Date().toISOString();
    this.db
      .prepare(
        `UPDATE tasks
         SET title = ?, description = ?, status = ?, priority = ?, assigneeId = ?, dueDate = ?, updatedAt = ?
         WHERE id = ?`
      )
      .run(title, description, status, priority, assigneeId, dueDate, now, Number(id));

    const updated = this.getTaskById(id);
    const actorName = this._getUserName(updates.actorId);

    if (updates.status !== undefined && updates.status !== existing.status) {
      this.eventBus.emit('task.status_changed', {
        task: updated,
        oldStatus: existing.status,
        newStatus: updates.status,
        actorName
      });
    }

    if (updates.assigneeId !== undefined && Number(updates.assigneeId) !== existing.assigneeId && updated.assigneeId) {
      this.eventBus.emit('task.assigned', {
        task: updated,
        actorName
      });
    }

    return updated;
  }

  deleteTask(id) {
    const res = this.db.prepare('DELETE FROM tasks WHERE id = ?').run(Number(id));
    return res.changes > 0;
  }

  checkDeadlines(withinHours = 24) {
    const thresholdIso = new Date(Date.now() + withinHours * 3600 * 1000).toISOString();
    const tasks = this.db
      .prepare(
        `SELECT * FROM tasks
         WHERE status != 'done'
           AND dueDate IS NOT NULL
           AND deadlineNotified = 0
           AND dueDate <= ?`
      )
      .all(thresholdIso);

    for (const task of tasks) {
      this.db.prepare('UPDATE tasks SET deadlineNotified = 1 WHERE id = ?').run(task.id);
      this.eventBus.emit('task.deadline_soon', { task });
    }

    return tasks.length;
  }

  _getUserName(userId) {
    if (!userId) return 'Система';
    const user = this.db.prepare('SELECT name FROM users WHERE id = ?').get(Number(userId));
    return user ? user.name : 'Система';
  }
}

module.exports = { TaskService };
