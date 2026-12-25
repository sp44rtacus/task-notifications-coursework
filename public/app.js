const state = {
  users: [],
  activeUserId: 1,
  tasks: [],
  jobs: [],
  notifications: [],
  unreadCount: 0,
  ws: null,
  reconnectTimer: null
};

const els = {
  activeUserSelect: document.getElementById('activeUserSelect'),
  wsStatus: document.getElementById('wsStatus'),
  bellBtn: document.getElementById('bellBtn'),
  unreadBadge: document.getElementById('unreadBadge'),
  notifDropdown: document.getElementById('notifDropdown'),
  notifList: document.getElementById('notifList'),
  readAllBtn: document.getElementById('readAllBtn'),
  taskAssignee: document.getElementById('taskAssignee'),
  filterSearch: document.getElementById('filterSearch'),
  filterAssignee: document.getElementById('filterAssignee'),
  filterStatus: document.getElementById('filterStatus'),
  tasksGrid: document.getElementById('tasksGrid'),
  createTaskForm: document.getElementById('createTaskForm'),
  checkDeadlinesBtn: document.getElementById('checkDeadlinesBtn'),
  prefsForm: document.getElementById('prefsForm'),
  prefInApp: document.getElementById('prefInApp'),
  prefEmail: document.getElementById('prefEmail'),
  prefPush: document.getElementById('prefPush'),
  prefOnAssign: document.getElementById('prefOnAssign'),
  prefOnStatus: document.getElementById('prefOnStatus'),
  prefOnDeadline: document.getElementById('prefOnDeadline'),
  prefEmailAddress: document.getElementById('prefEmailAddress'),
  enablePushBtn: document.getElementById('enablePushBtn'),
  queueMetrics: document.getElementById('queueMetrics'),
  jobsTableBody: document.getElementById('jobsTableBody'),
  emailsList: document.getElementById('emailsList'),
  refreshMonitorBtn: document.getElementById('refreshMonitorBtn'),
  exportCsvBtn: document.getElementById('exportCsvBtn'),
  editTaskModal: document.getElementById('editTaskModal'),
  editTaskForm: document.getElementById('editTaskForm'),
  editTaskIdLabel: document.getElementById('editTaskIdLabel'),
  editTaskId: document.getElementById('editTaskId'),
  editTaskTitle: document.getElementById('editTaskTitle'),
  editTaskDesc: document.getElementById('editTaskDesc'),
  editTaskPriority: document.getElementById('editTaskPriority'),
  editTaskAssignee: document.getElementById('editTaskAssignee'),
  editTaskDueDate: document.getElementById('editTaskDueDate'),
  closeEditModalBtn: document.getElementById('closeEditModalBtn'),
  cancelEditModalBtn: document.getElementById('cancelEditModalBtn'),
  toastContainer: document.getElementById('toastContainer')
};

async function api(url, options = {}) {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || 'Ошибка запроса');
  return data;
}

async function safeAction(fn) {
  try {
    await fn();
  } catch (err) {
    showToast('Ошибка', err.message || 'Непредвиденная ошибка', true);
  }
}

function parseDueDateInput(rawValue) {
  if (!rawValue) return null;
  const parsed = new Date(rawValue);
  if (Number.isNaN(parsed.getTime())) {
    throw new Error('Некорректный формат даты дедлайна');
  }
  const year = parsed.getFullYear();
  if (year < 2020 || year > 2099) {
    throw new Error('Год дедлайна должен быть от 2020 до 2099');
  }
  return parsed.toISOString();
}

function toLocalDatetimeValue(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '';
  const pad = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

async function init() {
  bindTabs();
  bindEvents();
  await loadUsers();
  await Promise.all([loadTasks(), loadNotifications(), loadPreferences(), loadMonitor()]);
  connectWebSocket();
}

function bindTabs() {
  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
      document.querySelectorAll('.tab-panel').forEach((p) => p.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add('active');
    });
  });
}

function bindEvents() {
  els.activeUserSelect.addEventListener('change', (e) => safeAction(async () => {
    state.activeUserId = Number(e.target.value);
    connectWebSocket();
    await Promise.all([loadNotifications(), loadPreferences()]);
  }));

  els.bellBtn.addEventListener('click', () => {
    els.notifDropdown.classList.toggle('hidden');
  });

  document.addEventListener('click', (e) => {
    if (!e.target.closest('.bell-wrapper')) {
      els.notifDropdown.classList.add('hidden');
    }
  });

  els.readAllBtn.addEventListener('click', () => safeAction(async () => {
    await api('/api/notifications/read-all', {
      method: 'POST',
      body: JSON.stringify({ userId: state.activeUserId })
    });
    await loadNotifications();
  }));

  els.createTaskForm.addEventListener('submit', (e) => {
    e.preventDefault();
    safeAction(async () => {
      const dueDate = parseDueDateInput(document.getElementById('taskDueDate').value);
      await api('/api/tasks', {
        method: 'POST',
        body: JSON.stringify({
          title: document.getElementById('taskTitle').value,
          description: document.getElementById('taskDesc').value,
          priority: document.getElementById('taskPriority').value,
          assigneeId: Number(els.taskAssignee.value),
          creatorId: state.activeUserId,
          actorId: state.activeUserId,
          dueDate
        })
      });
      els.createTaskForm.reset();
      await loadTasks();
    });
  });

  let searchTimer = null;
  els.filterSearch.addEventListener('input', () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => safeAction(loadTasks), 200);
  });
  els.filterStatus.addEventListener('change', () => safeAction(loadTasks));
  els.filterAssignee.addEventListener('change', () => safeAction(loadTasks));

  els.checkDeadlinesBtn.addEventListener('click', () => safeAction(async () => {
    const res = await api('/api/tasks/check-deadlines', {
      method: 'POST',
      body: JSON.stringify({ withinHours: 24 })
    });
    showToast('Проверка дедлайнов', `Отправлено уведомлений по задачам: ${res.notifiedTasks}`);
  }));

  els.prefsForm.addEventListener('submit', (e) => {
    e.preventDefault();
    safeAction(async () => {
      await api(`/api/preferences/${state.activeUserId}`, {
        method: 'PUT',
        body: JSON.stringify({
          inApp: els.prefInApp.checked,
          email: els.prefEmail.checked,
          push: els.prefPush.checked,
          onAssign: els.prefOnAssign.checked,
          onStatus: els.prefOnStatus.checked,
          onDeadline: els.prefOnDeadline.checked,
          emailAddress: els.prefEmailAddress.value
        })
      });
      showToast('Настройки сохранены', 'Предпочтения каналов и событий обновлены.');
    });
  });

  els.enablePushBtn.addEventListener('click', () => safeAction(async () => {
    if (!('Notification' in window)) {
      throw new Error('Браузер не поддерживает Web Notifications API');
    }
    const perm = await Notification.requestPermission();
    if (perm === 'granted') {
      await api('/api/push/subscribe', {
        method: 'POST',
        body: JSON.stringify({
          userId: state.activeUserId,
          endpoint: `browser://user-${state.activeUserId}-${navigator.userAgent.slice(0, 24)}`,
          userAgent: navigator.userAgent
        })
      });
      showToast('Web Push включён', 'Браузер подписан на push-уведомления.');
    } else {
      showToast('Web Push отклонён', `Статус разрешения: ${perm}`, true);
    }
  }));

  els.refreshMonitorBtn.addEventListener('click', () => safeAction(loadMonitor));
  els.exportCsvBtn.addEventListener('click', exportJobsCsv);

  els.closeEditModalBtn.addEventListener('click', closeEditModal);
  els.cancelEditModalBtn.addEventListener('click', closeEditModal);
  els.editTaskForm.addEventListener('submit', (e) => {
    e.preventDefault();
    safeAction(async () => {
      const id = Number(els.editTaskId.value);
      const dueDate = parseDueDateInput(els.editTaskDueDate.value);
      await api(`/api/tasks/${id}`, {
        method: 'PATCH',
        body: JSON.stringify({
          title: els.editTaskTitle.value,
          description: els.editTaskDesc.value,
          priority: els.editTaskPriority.value,
          assigneeId: Number(els.editTaskAssignee.value),
          dueDate,
          actorId: state.activeUserId
        })
      });
      closeEditModal();
      await loadTasks();
      showToast('Задача обновлена', `Изменения в задаче #${id} сохранены.`);
    });
  });
}

async function loadUsers() {
  state.users = await api('/api/users');
  els.activeUserSelect.innerHTML = state.users
    .map((u) => `<option value="${u.id}">${u.name} (${u.role})</option>`)
    .join('');

  const assigneeOpts = state.users
    .map((u) => `<option value="${u.id}">${u.name}</option>`)
    .join('');
  els.taskAssignee.innerHTML = assigneeOpts;
  els.editTaskAssignee.innerHTML = assigneeOpts;

  els.filterAssignee.innerHTML =
    '<option value="">Все исполнители</option>' + assigneeOpts;

  state.activeUserId = Number(els.activeUserSelect.value || 1);
}

async function loadTasks() {
  const params = new URLSearchParams();
  if (els.filterStatus.value) params.set('status', els.filterStatus.value);
  if (els.filterAssignee.value) params.set('assigneeId', els.filterAssignee.value);
  if (els.filterSearch.value.trim()) params.set('search', els.filterSearch.value.trim());

  state.tasks = await api(`/api/tasks?${params.toString()}`);
  renderTasks();
}

function getDeadlineBadge(task) {
  if (!task.dueDate || task.status === 'done') return '';
  const diffMs = new Date(task.dueDate).getTime() - Date.now();
  if (diffMs < 0) return '<span class="pill deadline-overdue">Просрочено</span>';
  if (diffMs < 24 * 3600 * 1000) return '<span class="pill deadline-soon">Скоро дедлайн</span>';
  return '';
}

function renderTasks() {
  if (!state.tasks.length) {
    els.tasksGrid.innerHTML = '<p class="muted">Задачи не найдены.</p>';
    return;
  }

  const priorityLabels = { high: 'Высокий', medium: 'Средний', low: 'Низкий' };
  els.tasksGrid.innerHTML = state.tasks
    .map((t) => `
      <article class="task-card">
        <div class="task-top">
          <span class="muted">#${t.id}</span>
          <div>
            ${getDeadlineBadge(t)}
            <span class="pill priority-${t.priority}">${priorityLabels[t.priority] || t.priority}</span>
          </div>
        </div>
        <h3 class="task-title">${escapeHtml(t.title)}</h3>
        <p class="task-desc">${escapeHtml(t.description || 'Без описания')}</p>
        <div class="task-meta">
          <span>Исп.: ${escapeHtml(t.assigneeName || 'Не назначен')}</span>
          <span>${t.dueDate ? new Date(t.dueDate).toLocaleString('ru-RU', { dateStyle: 'short', timeStyle: 'short' }) : 'Без срока'}</span>
        </div>
        <div class="task-controls">
          <select onchange="updateTaskStatus(${t.id}, this.value)">
            <option value="todo" ${t.status === 'todo' ? 'selected' : ''}>К выполнению</option>
            <option value="in_progress" ${t.status === 'in_progress' ? 'selected' : ''}>В работе</option>
            <option value="done" ${t.status === 'done' ? 'selected' : ''}>Выполнено</option>
          </select>
          <select onchange="updateTaskAssignee(${t.id}, this.value)">
            ${state.users
              .map(
                (u) =>
                  `<option value="${u.id}" ${Number(t.assigneeId) === u.id ? 'selected' : ''}>${u.name}</option>`
              )
              .join('')}
          </select>
          <button class="btn-secondary btn-sm" onclick="openEditModal(${t.id})" title="Редактировать">✎</button>
          <button class="btn-danger-outline" onclick="deleteTask(${t.id})" title="Удалить">✕</button>
        </div>
      </article>
    `)
    .join('');
}

window.openEditModal = (id) => {
  const task = state.tasks.find((t) => t.id === id);
  if (!task) return;
  els.editTaskId.value = task.id;
  els.editTaskIdLabel.textContent = `#${task.id}`;
  els.editTaskTitle.value = task.title;
  els.editTaskDesc.value = task.description || '';
  els.editTaskPriority.value = task.priority;
  els.editTaskAssignee.value = task.assigneeId || state.users[0]?.id || 1;
  els.editTaskDueDate.value = toLocalDatetimeValue(task.dueDate);
  els.editTaskModal.classList.remove('hidden');
};

function closeEditModal() {
  els.editTaskModal.classList.add('hidden');
}

window.updateTaskStatus = (id, status) => safeAction(async () => {
  await api(`/api/tasks/${id}`, {
    method: 'PATCH',
    body: JSON.stringify({ status, actorId: state.activeUserId })
  });
  await loadTasks();
});

window.updateTaskAssignee = (id, assigneeId) => safeAction(async () => {
  await api(`/api/tasks/${id}`, {
    method: 'PATCH',
    body: JSON.stringify({ assigneeId: Number(assigneeId), actorId: state.activeUserId })
  });
  await loadTasks();
});

window.deleteTask = (id) => safeAction(async () => {
  await api(`/api/tasks/${id}`, { method: 'DELETE' });
  await loadTasks();
});

async function loadNotifications() {
  const data = await api(`/api/notifications?userId=${state.activeUserId}`);
  state.notifications = data.items;
  state.unreadCount = data.unreadCount;
  renderNotifications();
}

function renderNotifications() {
  if (state.unreadCount > 0) {
    els.unreadBadge.textContent = state.unreadCount;
    els.unreadBadge.classList.remove('hidden');
  } else {
    els.unreadBadge.classList.add('hidden');
  }

  if (!state.notifications.length) {
    els.notifList.innerHTML = '<div class="notif-item muted">Уведомлений пока нет</div>';
    return;
  }

  els.notifList.innerHTML = state.notifications
    .map(
      (n) => `
      <div class="notif-item ${n.isRead ? '' : 'unread'}" onclick="markAsRead(${n.id})">
        <div class="notif-item-title">${escapeHtml(n.title)}</div>
        <div class="notif-item-msg">${escapeHtml(n.message)}</div>
        <div class="notif-item-time">${new Date(n.createdAt).toLocaleString('ru-RU')}</div>
      </div>
    `
    )
    .join('');
}

window.markAsRead = (id) => safeAction(async () => {
  await api(`/api/notifications/${id}/read`, { method: 'PATCH' });
  await loadNotifications();
});

async function loadPreferences() {
  const prefs = await api(`/api/preferences/${state.activeUserId}`);
  els.prefInApp.checked = Boolean(prefs.inApp);
  els.prefEmail.checked = Boolean(prefs.email);
  els.prefPush.checked = Boolean(prefs.push);
  els.prefOnAssign.checked = prefs.onAssign !== undefined ? Boolean(prefs.onAssign) : true;
  els.prefOnStatus.checked = prefs.onStatus !== undefined ? Boolean(prefs.onStatus) : true;
  els.prefOnDeadline.checked = prefs.onDeadline !== undefined ? Boolean(prefs.onDeadline) : true;
  els.prefEmailAddress.value = prefs.emailAddress;
}

async function loadMonitor() {
  const [jobs, emails] = await Promise.all([api('/api/queue/jobs'), api('/api/emails')]);
  state.jobs = jobs;

  const sentCount = jobs.filter((j) => j.status === 'sent').length;
  const pendingCount = jobs.filter((j) => j.status === 'pending' || j.status === 'processing').length;
  const failedCount = jobs.filter((j) => j.status === 'failed').length;
  const rate = jobs.length ? Math.round((sentCount / jobs.length) * 100) : 100;

  els.queueMetrics.innerHTML = `
    <div class="metric-card"><strong>${jobs.length}</strong><span>Всего заданий</span></div>
    <div class="metric-card"><strong style="color:var(--success)">${sentCount}</strong><span>Доставлено (${rate}%)</span></div>
    <div class="metric-card"><strong style="color:var(--warning)">${pendingCount}</strong><span>В очереди</span></div>
    <div class="metric-card"><strong style="color:var(--danger)">${failedCount}</strong><span>Ошибки (failed)</span></div>
  `;

  els.jobsTableBody.innerHTML = jobs
    .map(
      (j) => `
      <tr>
        <td>#${j.id}</td>
        <td><code>${j.channel}</code></td>
        <td>${j.eventType}</td>
        <td><span class="pill status-${j.status}">${j.status}</span></td>
        <td>${j.attempts}/${j.maxAttempts}</td>
        <td class="muted">${escapeHtml(j.lastError || '—')}</td>
        <td>${j.status === 'failed' ? `<button class="btn-secondary btn-sm" onclick="retryJob(${j.id})">Повторить</button>` : '—'}</td>
      </tr>
    `
    )
    .join('');

  els.emailsList.innerHTML = emails.length
    ? emails
        .map(
          (e) => `
        <div class="email-card">
          <h4>${escapeHtml(e.subject)}</h4>
          <div class="muted">Кому: ${escapeHtml(e.toEmail)} | ${new Date(e.createdAt).toLocaleString('ru-RU')}</div>
          <p>${escapeHtml(e.bodyText)}</p>
        </div>
      `
        )
        .join('')
    : '<p class="muted">Письма ещё не отправлялись.</p>';
}

window.retryJob = (id) => safeAction(async () => {
  await api(`/api/queue/jobs/${id}/retry`, { method: 'POST' });
  showToast('Повторная отправка', `Задание #${id} возвращено в очередь.`);
  await loadMonitor();
});

function exportJobsCsv() {
  const header = ['id', 'userId', 'taskId', 'eventType', 'channel', 'status', 'attempts', 'maxAttempts', 'lastError', 'createdAt'];
  const rows = state.jobs.map((j) =>
    header.map((k) => `"${String(j[k] ?? '').replaceAll('"', '""')}"`).join(',')
  );
  const csv = [header.join(','), ...rows].join('\n');
  const blob = new Blob(['\uFEFF' + csv], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `notification_jobs_${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
  URL.revokeObjectURL(url);
}

function connectWebSocket() {
  clearTimeout(state.reconnectTimer);
  if (state.ws) {
    state.ws.onclose = null;
    state.ws.close();
  }

  const proto = location.protocol === 'https:' ? 'wss:' : 'ws:';
  const ws = new WebSocket(`${proto}//${location.host}/ws?userId=${state.activeUserId}`);
  state.ws = ws;

  ws.onopen = () => {
    els.wsStatus.className = 'ws-badge connected';
    els.wsStatus.querySelector('span:last-child').textContent = 'WS: подключено';
  };

  ws.onclose = () => {
    els.wsStatus.className = 'ws-badge disconnected';
    els.wsStatus.querySelector('span:last-child').textContent = 'WS: переподключение...';
    state.reconnectTimer = setTimeout(connectWebSocket, 3000);
  };

  ws.onmessage = (event) => {
    const msg = JSON.parse(event.data);
    if (msg.type === 'notification:new') {
      showToast(msg.data.title, msg.data.message);
      loadNotifications();
    } else if (msg.type === 'notification:read') {
      loadNotifications();
    } else if (msg.type === 'queue:updated') {
      loadMonitor();
    } else if (msg.type === 'push:dispatch') {
      if ('Notification' in window && Notification.permission === 'granted') {
        new Notification(msg.data.title, { body: msg.data.body });
      }
    }
  };
}

function showToast(title, message, isError = false) {
  const el = document.createElement('div');
  el.className = isError ? 'toast error' : 'toast';
  el.innerHTML = `<strong>${escapeHtml(title)}</strong><span>${escapeHtml(message)}</span>`;
  els.toastContainer.appendChild(el);
  setTimeout(() => el.remove(), 4500);
}

function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

init().catch((err) => showToast('Ошибка инициализации', err.message, true));
