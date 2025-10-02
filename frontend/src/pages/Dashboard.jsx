import React from 'react';
import { Link } from 'react-router-dom';
import '../styles/Dashboard.css';

const Dashboard = () => {
  return (
    <div className="dashboard-main">

      <div className='decoration'>
        <div className="oval1"></div>
        <div className="oval2"></div>
        <div className="oval3"></div>
        <div className="oval4"></div>
        <div className="oval5"></div>
      </div>

      <div className="dashboard-content">
      <h1 className="welcome">Добро пожаловать в сервис анализа полетов БПЛА</h1>
      <p>Сервис предназначен для визуализации и анализа статистики полетов гражданских беспилотников по регионам Российской Федерации.</p>
    
      <div className="dashboard-cards">
        <div className="card">
          <h3>Загрузка данных</h3>
          <p>Загрузите пакеты стандартных сообщений для анализа.</p>
          <Link to="/upload" className="card-button">Перейти</Link>
        </div>
        
        <div className="card">
          <h3>Аналитика</h3>
          <p>Просмотрите аналитические данные и визуализации.</p>
          <Link to="/analytics" className="card-button">Перейти</Link>
        </div>
        
        <div className="card">
          <h3>Отчеты</h3>
          <p>Сформируйте и экспортируйте отчеты.</p>
          <Link to="/reports" className="card-button">Перейти</Link>
        </div>
      </div>
      
      <div className="dashboard-widgets">
        <div className="widget">
          <h4>Общая статистика</h4>
          <p>Общее количество полетов: <strong>12,450</strong></p>
          <p>Активных регионов: <strong>78</strong></p>
        </div>
      </div>
    </div>
    </div>
  );
};

// Обязательный экспорт по умолчанию

export default Dashboard;