// frontend/setupProxy.js
const { createProxyMiddleware } = require('http-proxy-middleware');

module.exports = function(app) {
  app.use(
    '/api', // Все запросы, начинающиеся с /api, будут проксированы
    createProxyMiddleware({
      target: 'http://backend:8000', // Адрес твоего FastAPI бэкенда
      changeOrigin: true,
      pathRewrite: {
        '^/api': '', // Убираем /api из пути при перенаправлении на бэкенд
      },
    })
  );
};