import React, { useState } from 'react';
import ReportExporter from '../components/ReportExporter';
import '../styles/Reports.css';

const Reports = () => {
  const [reportType, setReportType] = useState('json');
  
  const handleReportTypeChange = (e) => {
    setReportType(e.target.value);
  };

  return (
    <div className="reports">
      <h2>Отчеты</h2>
      <p>Сформируйте и экспортируйте отчеты по анализу полетов БАС.</p>
      
      <div className="report-options">
        <div className="option-group">
          <label>
            <input
              type="radio"
              value="json"
              checked={reportType === 'json'}
              onChange={handleReportTypeChange}
            />
            Данные (JSON)
          </label>
        </div>
        
        <div className="option-group">
          <label>
            <input
              type="radio"
              value="png"
              checked={reportType === 'png'}
              onChange={handleReportTypeChange}
            />
            График (PNG)
          </label>
        </div>
      </div>
      
      <ReportExporter reportType={reportType} />
    </div>
  );
};

// Обязательный экспорт по умолчанию
export default Reports;