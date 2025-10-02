import React, { useState } from 'react';
import { saveAs } from 'file-saver';
import '../styles/ReportExporter.css';

const ReportExporter = ({ reportType }) => {
  const [isGenerating, setIsGenerating] = useState(false);
  
  const handleExport = () => {
    setIsGenerating(true);
    
    // Имитация генерации отчета
    setTimeout(() => {
      if (reportType === 'json') {
        // Создание и скачивание JSON файла
        const data = {
          title: "Отчет по полетам БАС",
          date: new Date().toISOString(),
          data: [
            { region: "Москва", flights: 1250, avgDuration: 45 },
            { region: "Санкт-Петербург", flights: 980, avgDuration: 38 }
          ]
        };
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        saveAs(blob, 'report.json');
      } else {
        // Создание и скачивание PNG файла (имитация)
        const canvas = document.createElement('canvas');
        canvas.width = 800;
        canvas.height = 600;
        const ctx = canvas.getContext('2d');
        ctx.fillStyle = '#f0f0f0';
        ctx.fillRect(0, 0, 800, 600);
        ctx.fillStyle = '#333';
        ctx.font = '24px Arial';
        ctx.fillText('Пример графика (PNG)', 50, 50);
        
        canvas.toBlob(blob => {
          saveAs(blob, 'chart.png');
        });
      }
      setIsGenerating(false);
    }, 1500);
  };

  return (
    <div className="report-exporter">
      <div className="preview">
        {reportType === 'json' ? (
          <pre className="json-preview">
{`{
  "title": "Отчет по полетам БАС",
  "date": "${new Date().toISOString()}",
  "data": [
    { "region": "Москва", "flights": 1250, "avgDuration": 45 },
    { "region": "Санкт-Петербург", "flights": 980, "avgDuration": 38 }
  ]
}`}
          </pre>
        ) : (
          <div className="chart-preview">
            <p>Предварительный просмотр графика</p>
            <div className="chart-placeholder">
              [График будет отображаться здесь]
            </div>
          </div>
        )}
      </div>
      
      <button 
        className="export-button"
        onClick={handleExport}
        disabled={isGenerating}
      >
        {isGenerating ? 'Генерация...' : 'Экспортировать отчет'}
      </button>
    </div>
  );
};

// Обязательный экспорт по умолчанию
export default ReportExporter;