const nodemailer = require('nodemailer');

class EmailChannel {
  constructor(db, options = {}) {
    this.db = db;
    this.failOnceEmails = new Set();

    if (options.transporter) {
      this.transporter = options.transporter;
    } else if (process.env.SMTP_HOST) {
      this.transporter = nodemailer.createTransport({
        host: process.env.SMTP_HOST,
        port: Number(process.env.SMTP_PORT || 587),
        secure: process.env.SMTP_SECURE === 'true',
        auth: process.env.SMTP_USER
          ? { user: process.env.SMTP_USER, pass: process.env.SMTP_PASS }
          : undefined
      });
    } else {
      this.transporter = nodemailer.createTransport({ jsonTransport: true });
    }
  }

  async send(job, payload) {
    const toEmail = payload.emailAddress;
    if (!toEmail) {
      throw new Error('Recipient email address is missing');
    }

    if (payload.simulateFailure || toEmail.includes('fail@')) {
      throw new Error(`Simulated SMTP delivery failure for ${toEmail}`);
    }

    // Демо-режим одноразового сбоя для проверки retry
    if (toEmail.includes('retry@') && !this.failOnceEmails.has(job.id)) {
      this.failOnceEmails.add(job.id);
      throw new Error('Temporary SMTP timeout (simulated for retry test)');
    }

    const subject = `[TaskFlow] ${payload.title}`;
    const bodyText = `${payload.title}\n\n${payload.message}\n\nСобытие: ${job.eventType}`;
    const bodyHtml = `
      <div style="font-family: Segoe UI, sans-serif; padding: 16px; border: 1px solid #e2e8f0; border-radius: 8px;">
        <h3 style="margin-top: 0; color: #4f46e5;">${escapeHtml(payload.title)}</h3>
        <p style="color: #1e293b;">${escapeHtml(payload.message)}</p>
        <hr style="border: none; border-top: 1px solid #e2e8f0;" />
        <small style="color: #64748b;">Событие системы: ${escapeHtml(job.eventType)} | Задача #${job.taskId || '-'}</small>
      </div>
    `;

    const info = await this.transporter.sendMail({
      from: process.env.SMTP_FROM || 'noreply@taskflow.local',
      to: toEmail,
      subject,
      text: bodyText,
      html: bodyHtml
    });

    const now = new Date().toISOString();
    const messageId = info.messageId || `msg-${Date.now()}`;
    this.db
      .prepare(
        `INSERT INTO email_outbox (userId, toEmail, subject, bodyText, bodyHtml, status, messageId, createdAt)
         VALUES (?, ?, ?, ?, ?, 'sent', ?, ?)`
      )
      .run(job.userId, toEmail, subject, bodyText, bodyHtml, messageId, now);

    return { messageId };
  }
}

function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

module.exports = { EmailChannel };
