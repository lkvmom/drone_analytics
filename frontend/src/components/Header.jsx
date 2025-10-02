import React from 'react';
import { Link } from 'react-router-dom';
import '../styles/Header.css';

const Navigation = () => {
  return(
    <nav className='nav-main'>
      <img 
        className='logo' 
        src={'https://cdn-icons-png.flaticon.com/128/11353/11353889.png'} 
        alt='Логотип'
      />
      <div className='nav-links-container'>
        <Link to="/" className="nav-link">Главная</Link>
        <Link to="/analytics" className="nav-link">Аналитика</Link>
        <Link to="/upload" className="nav-link">Загрузка данных</Link>
        <Link to="/reports" className="nav-link">Отчеты</Link>
      </div>
    </nav>
  )
}

export default Navigation;
