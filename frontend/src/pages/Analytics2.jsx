// frontend/src/pages/Analytics.jsx
import React, { useState, useEffect } from 'react';
import '../styles/Analytics.css';
import { fetchBasicMetrics, fetchFlightsPerRegion, fetchFlightDensity, fetchFlightsOverTime, fetchRegions } from '../services/api';
import ChartDisplay from '../components/FlightChart'; // Убедись, что этот компонент существует

const Analytics = () => {
  // --- Состояния для управления UI ---
  const [selectedMetric, setSelectedMetric] = useState('flights_per_region'); // Выбранная метрика
  const [dateFrom, setDateFrom] = useState(''); // Начальная дата
  const [dateTo, setDateTo] = useState('');     // Конечная дата
  const [regionId, setRegionId] = useState([]); // ID региона (если применимо)
  const [data, setData] = useState([]);        // Данные для отображения
  const [chartData, setChartData] = useState(null); // Данные для графика (если будет)
  const [loading, setLoading] = useState(false);   // Состояние загрузки
  const [error, setError] = useState(null);        // Сообщение об ошибке
  const [allRegions, setAllRegions] = useState([]); // <-- Новое состояние для ВСЕХ регионов
  const [filteredRegions, setFilteredRegions] = useState([]); // <-- Новое состояние для ОТФИЛЬТРОВАННЫХ регионов
  const [regionSearchTerm, setRegionSearchTerm] = useState(''); // <-- Новое состояние для поиска

  // --- Загрузка полного списка регионов ---
  useEffect(() => {
    const loadRegions = async () => {
      try {
        console.log("Analytics.jsx: Загрузка списка всех регионов...");
        const regionsData = await fetchRegions(); // <-- Вызов API
        console.log("Analytics.jsx: Получен список регионов:", regionsData);
        setAllRegions(regionsData);
        setFilteredRegions(regionsData); // Изначально показываем все
      } catch (err) {
        console.error("Analytics.jsx: Ошибка при загрузке списка регионов:", err);
        setError(err.message);
      }
    };

    loadRegions();
  }, []);

  // --- Фильтрация регионов по поисковому запросу ---
  useEffect(() => {
    if (regionSearchTerm === '') {
      setFilteredRegions(allRegions);
    } else {
      const term = regionSearchTerm.toLowerCase();
      const filtered = allRegions.filter(region =>
        region.name.toLowerCase().includes(term) ||
        (region.iso_code && region.iso_code.toLowerCase().includes(term))
      );
      setFilteredRegions(filtered);
    }
  }, [regionSearchTerm, allRegions]);

  const handleRegionCheckboxChange = (id) => {
    if (regionId.includes(id)) {
      // Если уже выбран, убираем
      setRegionId(regionId.filter((rid) => rid !== id));
    } else {
      // Если не выбран, добавляем
      setRegionId([...regionId, id]);
    }
  };


    // --- Обработчики изменений ---
  const handleMetricChange = (e) => setSelectedMetric(e.target.value);
  const handleDateFromChange = (e) => setDateFrom(e.target.value);
  const handleDateToChange = (e) => setDateTo(e.target.value);
  const handleRegionSearchChange = (e) => setRegionSearchTerm(e.target.value);

    // --- Обработчик "Выбрать все" ---
  const handleSelectAllRegions = () => {
    const allIds = allRegions.map(region => region.id);
    setRegionId(allIds);
  };

  // --- Обработчик "Снять выделение" ---
  const handleClearAllRegions = () => {
    setRegionId([]);
  };
  
  // --- Функция для загрузки данных по выбранной метрике ---
  const loadData = async () => {
    setLoading(true);
    setError(null);
    setData([]);
    setChartData(null);

    try {
      // Подготавливаем параметры для API
      const params = {};
      if (dateFrom) params.date_from = dateFrom;
      if (dateTo) params.date_to = dateTo;
      // region_id добавляется только для метрик, где это применимо
      // В данном случае, добавим его для всех, бэкенд сам решит, использовать его или нет
      if (regionId && regionId.length > 0) {
        params.region_ids = regionId.join(',');  // или передай как массив
      }

      let resultData = [];
      let resultChartData = null;

      switch (selectedMetric) {
        case 'basic':
          // Базовые метрики - это объект, а не массив
          const basicData = await fetchBasicMetrics(params);
          // Преобразуем объект в массив для отображения в таблице
          resultData = [{
            "Метрика": "Всего полетов",
            "Значение": basicData.total_flights
          }, {
            "Метрика": "Средняя длительность (мин)",
            "Значение": basicData.average_duration_minutes?.toFixed(2)
          }, {
            "Метрика": "Макс. длительность (мин)",
            "Значение": basicData.max_duration_minutes?.toFixed(2)
          }, {
            "Метрика": "Мин. длительность (мин)",
            "Значение": basicData.min_duration_minutes?.toFixed(2)
          }];
          break;

        case 'flights_per_region':
            const flightsPerRegionParams = {};
            if (dateFrom) flightsPerRegionParams.date_from = `${dateFrom}T00:00:00`;
            if (dateTo) flightsPerRegionParams.date_to = `${dateTo}T23:59:59`;
            // Добавляем region_id для фильтрации
            if (regionId) flightsPerRegionParams.region_id = parseInt(regionId, 10);
            
            resultData = await fetchFlightsPerRegion(params);
          // Подготовим данные для графика (например, Chart.js)
            
            resultChartData = {
            labels: resultData.map(item => item.region_name),
            datasets: [{
              label: 'Количество полетов',
              data: resultData.map(item => item.flight_count),
              backgroundColor: 'rgba(54, 162, 235, 0.6)',
              borderColor: 'rgba(54, 162, 235, 1)',
              borderWidth: 1
            }]
          };
          break;

        case 'flight_density':
          resultData = await fetchFlightDensity(params);
          // Подготовим данные для графика
          resultChartData = {
            labels: resultData.map(item => item.region_name),
            datasets: [{
              label: 'Плотность полетов (на 1000 км²)',
              data: resultData.map(item => item.density_per_1000_km2?.toFixed(2)),
              backgroundColor: 'rgba(255, 99, 132, 0.6)',
              borderColor: 'rgba(255, 99, 132, 1)',
              borderWidth: 1
            }]
          };
          break;

        case 'flights_over_time':
          // Для динамики по времени добавим группировку
          params.group_by = 'day'; // Можно сделать выбор через UI
          resultData = await fetchFlightsOverTime(params);
          // Подготовим данные для графика
          resultChartData = {
            labels: resultData.map(item => item.period),
            datasets: [{
              label: 'Количество полетов',
              data: resultData.map(item => item.flight_count),
              fill: false,
              borderColor: 'rgb(75, 192, 192)',
              tension: 0.1
            }]
          };
          break;

        default:
          throw new Error(`Неизвестная метрика: ${selectedMetric}`);
      }

      setData(resultData);
      setChartData(resultChartData);

    } catch (err) {
      console.error("Ошибка при загрузке данных:", err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // --- Обработчик сброса фильтров ---
const handleReset = () => {
    setDateFrom('');
    setDateTo('');
    setRegionId([]);
    setRegionSearchTerm('');
    setFilteredRegions(allRegions); // Сбрасываем фильтр поиска
    setData([]);
    setChartData(null);
    setError(null);
    // setSelectedMetric оставляем прежним
  };

  // --- Автозагрузка при изменении selectedMetric (опционально) ---
  // useEffect(() => {
  //   if (selectedMetric) {
  //     loadData();
  //   }
  // }, [selectedMetric]);

  // --- Основной return компонента ---
  return (
    <div className="analytics">
      <h2>Аналитика полетов</h2>

      {/* --- Форма фильтров --- */}
      <div className="filters">
        <div className="filter-group">
          <label htmlFor="metric-select">Выберите метрику:</label>
          <select
            id="metric-select"
            value={selectedMetric}
            onChange={(e) => setSelectedMetric(e.target.value)}
          >
            <option value="basic">Базовые метрики</option>
            <option value="flights_per_region">Количество полетов по регионам</option>
            <option value="flight_density">Плотность полетов по регионам</option>
            <option value="flights_over_time">Динамика полетов во времени</option>
          </select>
        </div>

        <div className="filter-group">
          <label htmlFor="date-from">Дата начала:</label>
          <input
            type="date"
            id="date-from"
            value={dateFrom}
            onChange={(e) => setDateFrom(e.target.value)}
          />
        </div>

        <div className="filter-group">
          <label htmlFor="date-to">Дата окончания:</label>
          <input
            type="date"
            id="date-to"
            value={dateTo}
            onChange={(e) => setDateTo(e.target.value)}
          />
        </div>

        {/* Фильтр по региону с поиском (показываем только для некоторых метрик) */}
        {(selectedMetric === 'basic' || selectedMetric === 'flights_per_region' || selectedMetric === 'flight_density') && (
          <div className="filter-group">
            <label htmlFor="region-search">Регион:</label>
            {/* Поле поиска */}
            <input
              type="text"
              id="region-search"
              placeholder="Начните вводить название региона..."
              value={regionSearchTerm}
              onChange={handleRegionSearchChange}
            />
            
            <div className="region-selector">
              <div className="region-selector-actions">
                <button type="button" onClick={handleSelectAllRegions}>
                  Выбрать все
                </button>
                <button type="button" onClick={handleClearAllRegions}>
                  Снять выделение
                </button>
                <span>Выбрано: {regionId.length} из {allRegions.length}</span>
              </div>
              
              <div className="region-list">
                {filteredRegions.length > 0 ? (
                  filteredRegions.map((region) => (
                    <div key={region.id} className="region-item">
                      <label>
                        <input
                          type="checkbox"
                          checked={regionId.includes(region.id)}
                          onChange={() => handleRegionCheckboxChange(region.id)}
                        />
                        {region.name} ({region.iso_code})
                      </label>
                    </div>
                  ))
                ) : (
                  <p>Регионы не найдены</p>
                )}
              </div>
            </div>
          </div>
        )}

        <div className="filter-actions">
          <button onClick={loadData} disabled={loading}>
            {loading ? 'Загрузка...' : 'Получить данные'}
          </button>
          <button onClick={handleReset} disabled={loading}>
            Сбросить фильтры
          </button>
        </div>
      </div>

      {/* --- Отображение состояния загрузки и ошибок --- */}
      {loading && <div className="loading">Загрузка данных...</div>}
      {error && <div className="error">Ошибка: {error}</div>}

      {/* --- Отображение данных --- */}
      {data.length > 0 && (
        <div className="results">
          <h3 style={{color: 'white'}}>Результаты</h3>
          {selectedMetric === 'basic' ? (
            // Отображение базовых метрик в виде таблицы
            <table className="data-table">
              <thead>
                <tr>
                  <th>Метрика</th>
                  <th>Значение</th>
                </tr>
              </thead>
              <tbody>
                {data.map((item, index) => (
                  <tr key={index}>
                    <td>{item["Метрика"]}</td>
                    <td>{item["Значение"]}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            // Отображение других метрик в виде таблицы
            <table className="data-table">
              <thead>
                <tr>
                  {Object.keys(data[0]).map((key) => (
                    <th key={key}>{key}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data.map((item, index) => (
                  <tr key={index}>
                    {Object.values(item).map((value, i) => (
                      <td key={i}>{value}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {/* --- Отображение графика --- */}
          {chartData && (
            <div className="chart-container">
                <ChartDisplay data={chartData} type={selectedMetric === 'flights_over_time' ? 'line' : 'bar'} />
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default Analytics;