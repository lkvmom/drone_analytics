import React from 'react';
import '../styles/RegionTable.css';

const RegionTable = ({ regions }) => {
  // Проверка наличия данных
  if (!regions || regions.length === 0) {
    return (
      <div className="table-container">
        <p>Нет данных для отображения</p>
      </div>
    );
  }

  return (
    <div className="table-container">
      <table className="region-table">
        <thead>
          <tr>
            <th>Регион</th>
            <th>Количество полетов</th>
            <th>Средняя длительность (мин)</th>
            <th>Пиковая нагрузка</th>
          </tr>
        </thead>
        <tbody>
          {regions.map(region => (
            <tr key={region.id}>
              <td>{region.name}</td>
              <td>{region.flights}</td>
              <td>{region.avgDuration}</td>
              <td>{region.peakLoad}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

// Обязательный экспорт по умолчанию
export default RegionTable;