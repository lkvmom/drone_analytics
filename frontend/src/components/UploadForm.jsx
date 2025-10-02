// UploadData.jsx — компонент загрузки данных с валидацией, прогрессом и настоящей отправкой на сервер

import React, { useState, useCallback, useRef } from 'react';
import '../styles/UploadData.css';

const UploadData = () => {
  // Состояния для управления UI
  const [uploadStatus, setUploadStatus] = useState(null); // null | 'uploading' | 'success' | 'error'
  const [uploadMessage, setUploadMessage] = useState(''); // Текстовое сообщение пользователю
  const [progress, setProgress] = useState(0);            // Прогресс загрузки (0–100%)
  const [isUploading, setIsUploading] = useState(false);  // Блокировка кнопки во время загрузки

  // Ссылка на input для программного открытия
  const fileInputRef = useRef(null);

  //  Сброс всех состояний перед новой загрузкой
  const resetUploadState = useCallback(() => {
    setUploadStatus(null);
    setUploadMessage('');
    setProgress(0);
    setIsUploading(false);
    // Очищаем выбранный файл (если нужно)
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  }, []);

  //  Валидация файла: тип и размер
  const validateFile = (file) => {
    if (!file) return 'Файл не выбран';

    // Разрешённые MIME-типы (обновлено: добавлены Excel-форматы)
    const allowedTypes = [
      'application/json',
      'text/csv',
      'application/vnd.ms-excel', // .xls
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' // .xlsx
    ];
    if (!allowedTypes.includes(file.type)) {
      return 'Неверный формат. Разрешены: .json, .csv, .xlsx, .xls';
    }

    // Макс. размер — 10 МБ
    const maxSize = 20 * 1024 * 1024;
    if (file.size > maxSize) {
      return 'Файл слишком большой (макс. >20 МБ)';
    }

    return null; // Всё ок
  };

  //  Обработка загрузки файла
  const handleUpload = async (file) => {
    // Сбрасываем предыдущее состояние
    resetUploadState();
    setIsUploading(true);

    // Валидация
    const error = validateFile(file);
    if (error) {
      setUploadStatus('error');
      setUploadMessage(error);
      setIsUploading(false);
      return;
    }

    // Устанавливаем стартовое состояние загрузки
    setUploadStatus('uploading');
    setUploadMessage('Загрузка данных...');
    setProgress(0);

    // Подготавливаем данные для отправки
    const formData = new FormData();
    formData.append('file', file); // Ключ должен совпадать с ожидаемым на бэкенде

    // Используем XMLHttpRequest для отслеживания прогресса
    const xhr = new XMLHttpRequest();

    //  Слушаем прогресс загрузки
    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable) {
        const percent = Math.round((event.loaded / event.total) * 100);
        setProgress(percent);
      }
    };

    //  Обработка ответа от сервера
    xhr.onload = () => {
      setIsUploading(false);
      try {
        const response = JSON.parse(xhr.responseText);
        if (xhr.status >= 200 && xhr.status < 300 && response.success) {
          setUploadStatus('success');
          setUploadMessage(response.message || `Файл ${file.name} успешно загружен!`);
        } else {
          // Ошибка от сервера
          setUploadStatus('error');
          setUploadMessage(response.error || 'Ошибка обработки на сервере');
        }
      } catch {
        // Некорректный JSON в ответе
        setUploadStatus('error');
        setUploadMessage('Некорректный ответ от сервера');
      }
    };

    //  Сетевая ошибка (нет связи, таймаут и т.д.)
    xhr.onerror = () => {
      setIsUploading(false);
      setUploadStatus('error');
      setUploadMessage('Ошибка сети. Проверьте подключение.');
    };

    // Отправляем запрос на бэкенд
    // Замени URL на твой реальный endpoint!
    xhr.open('POST', '/api/upload/', true);
    xhr.send(formData);
  };

  // Обработчик выбора файла через input
  const handleFileChange = (event) => {
    const file = event.target.files[0];
    if (file && !isUploading) {
      handleUpload(file);
    }
  };

  // Программное открытие файла (через кнопку)
  const triggerFileInput = () => {
    if (!isUploading && fileInputRef.current) {
      fileInputRef.current.click();
    }
  };

  return (
    <div className="upload-data">
      <h2>Загрузка данных</h2>
      <p>Загрузите пакет стандартных сообщений для анализа полетов БАС. Разрешены: .json, .csv, .xlsx, .xls</p>

      {/* Скрытый input для выбора файла */}
      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileChange}
        accept=".json,.csv,.xlsx,.xls" 
        style={{ display: 'none' }}
        disabled={isUploading}
      />

      {/* Кнопка выбора файла */}
      <button
        type="button"
        onClick={triggerFileInput}
        disabled={isUploading}
        className="upload-btn"
      >
        {isUploading ? 'Загрузка...' : 'Выбрать файл'}
      </button>

      {/* Кнопка сброса (после успеха/ошибки) */}
      {(uploadStatus === 'success' || uploadStatus === 'error') && (
        <button
          type="button"
          onClick={resetUploadState}
          className="reset-btn"
        >
          Загрузить другой файл
        </button>
      )}

      {/* === Отображение статуса === */}

      {/* Прогресс-бар во время загрузки */}
      {uploadStatus === 'uploading' && (
        <div className="status-message uploading">
          <p>{uploadMessage}</p>
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: `${progress}%` }} />
          </div>
          <span>{progress}%</span>
        </div>
      )}

      {/* Сообщение об успехе */}
      {uploadStatus === 'success' && (
        <div className="status-message success">
          <p>{uploadMessage}</p>
        </div>
      )}

      {/* Сообщение об ошибке */}
      {uploadStatus === 'error' && (
        <div className="status-message error">
          <p>{uploadMessage}</p>
        </div>
      )}
    </div>
  );
};

export default UploadData;