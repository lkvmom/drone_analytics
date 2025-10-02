// App.jsx
import React, { useState } from 'react'; // <-- Добавь useState
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Header from './components/Header';
import Dashboard from './pages/Dashboard';
import Analytics from './pages/Analytics2';
import UploadData from './pages/UploadData';
import Reports from './pages/Reports';
import { uploadFlightFile } from './services/api'; // <-- Импорт функции API

function App() {
  // Состояние для отображения сообщений на странице /upload
  const [uploadMessage, setUploadMessage] = useState({ type: '', text: '' });
  const [isUploading, setIsUploading] = useState(false);

  const handleUpload = async (file) => {
    if (!file) {
      setUploadMessage({ type: 'error', text: 'Файл не выбран.' });
      return;
    }

    setIsUploading(true);
    setUploadMessage({ type: '', text: '' }); // Очистить предыдущее сообщение

    try {
      console.log("App.jsx: Отправка файла на бэкенд:", file.name);
      const result = await uploadFlightFile(file); // <-- Вызов API
      console.log("App.jsx: Ответ от бэкенда:", result);

      setUploadMessage({
        type: 'success',
        text: `Файл успешно загружен! Обработано записей: ${result.processed_flights || result.message || 'N/A'}.`,
      });
    } catch (err) {
      console.error("App.jsx: Ошибка при загрузке файла:", err);
      // Объект ошибки может содержать response.data.detail от axios или просто message
      const errorMsg = err.response?.data?.detail || err.message || 'Неизвестная ошибка при загрузке файла.';
      setUploadMessage({ type: 'error', text: `Ошибка: ${errorMsg}` });
    } finally {
      setIsUploading(false);
    }
  };
  return (
    <Router>
      <div className="App">
        <Header />

        <Routes>
          {/* Dashboard — на всю ширину */}
          <Route path="/" element={<Dashboard />} />

          {/* Остальные страницы — в контейнере */}
          <Route
            path="/analytics"
            element={
              <main className="main-content">
                <Analytics />
              </main>
            }
          />
          <Route
            path="/upload"
            element={
              <main className="main-content">
                {/* Передаем props в UploadData */}
                <UploadData
                  onUpload={handleUpload}
                  message={uploadMessage} // Опционально: передаем сообщение для отображения
                  isUploading={isUploading} // Опционально: передаем состояние загрузки
                />
              </main>
            }
          />
          <Route
            path="/reports"
            element={
              <main className="main-content">
                <Reports />
              </main>
            }
          />
        </Routes>
      </div>
    </Router>
  );
}

export default App;