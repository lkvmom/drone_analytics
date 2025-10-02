// frontend/src/pages/Analytics.jsx
import React, { useState, useEffect } from 'react';
import { fetchBasicMetrics, fetchFlightsPerRegion, fetchFlightDensity, fetchFlightsOverTime, fetchChart } from '../services/api';
import '../styles/Analytics.css';

const Analytics = () => {
  const [basicMetrics, setBasicMetrics] = useState(null);
  const [flightsPerRegion, setFlightsPerRegion] = useState([]);
  const [flightDensity, setFlightDensity] = useState([]);
  const [flightsOverTime, setFlightsOverTime] = useState([]);
  const [chartUrl, setChartUrl] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const loadData = async () => {
      setLoading(true);
      setError(null);
      try {
        // Загружаем базовые метрики
        const basicData = await fetchBasicMetrics();
        setBasicMetrics(basicData);

        // Загружаем количество полетов по регионам
        const perRegionData = await fetchFlightsPerRegion();
        setFlightsPerRegion(perRegionData);

        // Загружаем плотность полетов по регионам
        const densityData = await fetchFlightDensity();
        setFlightDensity(densityData);

        // Загружаем динамику полетов во времени
        const overTimeData = await fetchFlightsOverTime({ group_by: 'day' });
        setFlightsOverTime(overTimeData);

        // Загружаем график
        const chartBlob = await fetchChart('/reports/chart/flights_per_region', { chart_format: 'png' });
        const chartUrl = URL.createObjectURL(chartBlob);
        setChartUrl(chartUrl);

      } catch (err) {
        console.error("Ошибка при загрузке аналитики:", err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, []);

  // Очистка URL графика при размонтировании компонента
  useEffect(() => {
    return () => {
      if (chartUrl) {
        URL.revokeObjectURL(chartUrl);
      }
    };
  }, [chartUrl]);

  if (loading) return <div className="loading">Загрузка аналитики...</div>;
  if (error) return <div className="error">Ошибка: {error}</div>;

  return (
    <div className="analytics">
      <h2>Аналитика полетов</h2>
      
      {/* Базовые метрики */}
      {basicMetrics && (
        <div className="metrics-summary">
          <h3>Сводка</h3>
          <p>Всего полетов: {basicMetrics.total_flights}</p>
          <p>Средняя длительность: {basicMetrics.average_duration_minutes?.toFixed(2)} мин</p>
          <p>Макс. длительность: {basicMetrics.max_duration_minutes?.toFixed(2)} мин</p>
          <p>Мин. длительность: {basicMetrics.min_duration_minutes?.toFixed(2)} мин</p>
        </div>
      )}

      {/* График */}
      <div className="chart-section">
        <h3>Количество полетов по регионам</h3>
        {chartUrl ? (
          <img src={chartUrl} alt="График полетов по регионам" style={{ maxWidth: '100%', height: 'auto' }} />
        ) : (
          <p>График не загружен</p>
        )}
      </div>

      {/* Таблица полетов по регионам */}
      <div className="table-section">
        <h3>Количество полетов по регионам</h3>
        <table className="data-table">
          <thead>
            <tr>
              <th>Регион</th>
              <th>Количество полетов</th>
            </tr>
          </thead>
          <tbody>
            {flightsPerRegion.map((item, index) => (
              <tr key={index}>
                <td>{item.region_name}</td>
                <td>{item.flight_count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Таблица плотности полетов */}
      <div className="table-section">
        <h3>Плотность полетов по регионам (на 1000 км²)</h3>
        <table className="data-table">
          <thead>
            <tr>
              <th>Регион</th>
              <th>Плотность (полетов/1000 км²)</th>
            </tr>
          </thead>
          <tbody>
            {flightDensity.map((item, index) => (
              <tr key={index}>
                <td>{item.region_name}</td>
                <td>{item.density_per_1000_km2?.toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Таблица динамики полетов */}
      <div className="table-section">
        <h3>Динамика полетов по дням</h3>
        <table className="data-table">
          <thead>
            <tr>
              <th>Дата</th>
              <th>Количество полетов</th>
            </tr>
          </thead>
          <tbody>
            {flightsOverTime.map((item, index) => (
              <tr key={index}>
                <td>{item.period}</td>
                <td>{item.flight_count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Analytics;