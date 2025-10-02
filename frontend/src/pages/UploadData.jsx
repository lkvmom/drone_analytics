// frontend/src/pages/UploadData.jsx
import React, { useState } from 'react';
// Убедись, что путь к UploadForm правильный
import UploadForm from '../components/UploadForm'; 
import '../styles/UploadData.css';

// ВАЖНО: Принимаем onUpload как prop
const UploadData = ({ onUpload }) => { 
  console.log('страница рендерится');
  
  const [uploadStatus, setUploadStatus] = useState(null);
  const [uploadMessage, setUploadMessage] = useState(''); 
  
  // Внутренняя функция handleUpload может быть, но она должна вызывать props.onUpload
  const handleInternalUpload = async (file) => {
    // Проверка, что файл действительно выбран
    if (!file) {
      setUploadStatus('error');
      setUploadMessage('Файл не выбран');
      return;
    }

    setUploadStatus('uploading');
    setUploadMessage('Загрузка данных...');

    try {
      // ВАЖНО: Вызываем функцию, переданную из App.jsx
      await onUpload(file);

      setUploadStatus('success');
      setUploadMessage(`Файл ${file.name} успешно загружен!`);
    } catch (error) {
      setUploadStatus('error');
      setUploadMessage(`Ошибка загрузки: ${error.message || 'Неизвестная ошибка'}`);
      console.error('Ошибка загрузки файла:', error);
    }
  };

  return (
    <div className="upload-data">
      <h2>Загрузка данных</h2>
      <p>Загрузите пакет стандартных сообщений для анализа полетов БАС.</p>
      
      {/* Передаем ВНУТРЕННЮЮ функцию handleInternalUpload в UploadForm */}
      {/* UploadForm должен вызвать эту функцию, когда пользователь выберет файл */}
      <UploadForm onUpload={handleInternalUpload} /> 
      
      {/* Отображение статуса и сообщения */}
      {uploadStatus && (
        <div className={`status-message ${uploadStatus}`}>
          <p>{uploadMessage}</p>
        </div>
      )}
    </div>
  );
};

export default UploadData;