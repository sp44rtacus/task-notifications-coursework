const { createApp } = require('./app');

const PORT = Number(process.env.PORT || 3000);
const instance = createApp();

instance.server.listen(PORT, () => {
  console.log(`TaskFlow Notify server running at http://localhost:${PORT}`);
});

process.on('SIGINT', () => {
  instance.close();
  process.exit(0);
});
