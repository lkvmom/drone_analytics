// frontend/vite.config.js
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // Настройка прокси
    proxy: {
      // Все запросы с префикса /api будут перенаправлены
      '/api': {
        target: 'http://backend:8000', // Адрес твоего FastAPI бэкенда
        changeOrigin: true,             // Менять ли Origin в запросе на target
        secure: false,                  // Если бэкенд использует самоподписанный сертификат
        // Переписываем путь: убираем /api из пути при перенаправлении
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
});