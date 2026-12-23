const { WebSocketServer } = require('ws');

class WsGateway {
  constructor() {
    this.wss = null;
    this.clientsByUser = new Map();
  }

  attach(httpServer) {
    this.wss = new WebSocketServer({ server: httpServer, path: '/ws' });

    this.wss.on('connection', (ws, req) => {
      const url = new URL(req.url, 'http://localhost');
      const userId = Number(url.searchParams.get('userId'));

      if (!userId || Number.isNaN(userId)) {
        ws.close(1008, 'Missing userId');
        return;
      }

      if (!this.clientsByUser.has(userId)) {
        this.clientsByUser.set(userId, new Set());
      }
      this.clientsByUser.get(userId).add(ws);

      ws.send(JSON.stringify({ type: 'connected', data: { userId } }));

      ws.on('close', () => {
        const set = this.clientsByUser.get(userId);
        if (set) {
          set.delete(ws);
          if (set.size === 0) {
            this.clientsByUser.delete(userId);
          }
        }
      });
    });
  }

  sendToUser(userId, type, data) {
    const set = this.clientsByUser.get(Number(userId));
    if (!set || set.size === 0) return 0;

    const payload = JSON.stringify({ type, data });
    let delivered = 0;
    for (const client of set) {
      if (client.readyState === 1) {
        client.send(payload);
        delivered++;
      }
    }
    return delivered;
  }

  broadcast(type, data) {
    if (!this.wss) return;
    const payload = JSON.stringify({ type, data });
    for (const client of this.wss.clients) {
      if (client.readyState === 1) {
        client.send(payload);
      }
    }
  }

  close() {
    if (this.wss) {
      for (const client of this.wss.clients) {
        client.terminate();
      }
      this.wss.close();
    }
  }
}

module.exports = { WsGateway };
