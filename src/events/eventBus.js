const { EventEmitter } = require('node:events');

class DomainEventBus extends EventEmitter {}

module.exports = { DomainEventBus };
