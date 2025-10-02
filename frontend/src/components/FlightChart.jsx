// frontend/src/components/ChartDisplay.jsx
import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar, Line } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  Legend
);

const ChartDisplay = ({ data, type = 'bar' }) => {
  if (!data) {
    return <div>Нет данных для графика</div>;
  }

  const commonOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Аналитика полетов',
      },
    },
  };

  if (type === 'line') {
    return <Line options={commonOptions} data={data} />;
  } else {
    return <Bar options={commonOptions} data={data} />;
  }
};

export default ChartDisplay;