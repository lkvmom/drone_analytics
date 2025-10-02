// frontend/src/components/FileUploader.js
import React, { useState } from 'react';
import { uploadFlightFile } from '../services/api';

const FileUploader = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState('');

  const handleFileChange = (event) => {
    setSelectedFile(event.target.files[0]);
    setMessage('');
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setMessage('Пожалуйста, выберите файл.');
      return;
    }

    try {
      setUploading(true);
      setMessage('Загрузка...');
      const result = await uploadFlightFile(selectedFile);
      setMessage(`Файл успешно загружен! Обработано: ${result.processed_flights} полетов.`);
      // Опционально: сбросить выбор файла или обновить список полетов
      setSelectedFile(null);
      document.getElementById('file-input').value = ''; // Сброс инпута
    } catch (err) {
      console.error("Ошибка загрузки:", err);
      setMessage(`Ошибка: ${err.message}`);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div>
      <h2>Загрузить файл с полетами</h2>
      <input type="file" id="file-input" accept=".xlsx,.xls" onChange={handleFileChange} disabled={uploading} />
      <button onClick={handleUpload} disabled={!selectedFile || uploading}>
        {uploading ? 'Загрузка...' : 'Загрузить'}
      </button>
      {message && <p>{message}</p>}
    </div>
  );
};

export default FileUploader;