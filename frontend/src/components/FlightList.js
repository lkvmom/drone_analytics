// frontend/src/components/FlightList.jsx
import React, { useState, useEffect } from 'react';
import { fetchFlights } from '../services/api'; // Импортируем функцию

const FlightList = () => {
  const [flights, setFlights] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const loadFlights = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await fetchFlights(0, 50); // Загружаем первые 50
        setFlights(data);
      } catch (err) {
        console.error("Ошибка загрузки полетов:", err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    loadFlights();
  }, []); // Пустой массив зависимостей - эффект выполнится один раз после монтирования

  if (loading) return <div>Загрузка полетов...</div>;
  if (error) return <div style={{ color: 'red' }}>Ошибка: {error}</div>;

  return (
    <div>
      <h2>Список последних полетов</h2>
      {flights.length > 0 ? (
        <ul>
          {flights.map((flight) => (
            <li key={flight.id || flight.sid}> {/* Используем id или sid как key */}
              SID: {flight.sid}, Вылет: {new Date(flight.dep_datetime).toLocaleString()}, Длительность: {flight.duration_minutes?.toFixed(2)} мин
            </li>
          ))}
        </ul>
      ) : (
        <p>Полеты не найдены.</p>
      )}
    </div>
  );
};

export default FlightList;