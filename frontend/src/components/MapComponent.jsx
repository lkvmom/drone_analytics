// src/components/MapComponent.jsx
import { useState, useEffect } from 'react';
import { MapContainer, TileLayer, GeoJSON } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import regionsGeoJson from '../data/russia-regions.json';
import { regionIdToName } from '../utils/regionIdToName';

const MapComponent = () => {
  const [regionStats, setRegionStats] = useState({});
  const [loading, setLoading] = useState(true); // ✅ Добавим состояние загрузки

  useEffect(() => {
    fetch('/api/metrics/')
      .then(res => res.json())
      .then(flights => {
        const agg = {};
        flights.forEach(flight => {
          const id = flight.region_id;
          if (id == null) return;
          if (!agg[id]) {
            agg[id] = { count: 0, totalDuration: 0 };
          }
          agg[id].count += 1;
          agg[id].totalDuration += flight.duration_minutes || 0;
        });

        const statsByName = {};
        Object.entries(agg).forEach(([id, data]) => {
          const name = regionIdToName[Number(id)] || `Регион ${id}`;
          statsByName[name] = {
            flightCount: data.count,
            avgDuration: data.totalDuration / data.count,
          };
        });

        console.log('regionStats:', statsByName); // ← отладка
        setRegionStats(statsByName);
        setLoading(false); // ✅ Убираем загрузку
      })
      .catch(err => {
        console.error('Ошибка загрузки данных:', err);
        setLoading(false); // ✅ Убираем загрузку даже при ошибке
      });
  }, []);

  // ✅ Функция нормализации
  const normalizeName = (name) => {
    const map = {
      "Бурятия": "Республика Бурятия",
      "Карачаево-Черкесская республика": "Карачаево-Черкесская Республика",
      "Сахалинская область": "Сахалинская область",
      "Воронежская область": "Воронежская область",
      "Томская область": "Томская область",
      "Новосибирская область": "Новосибирская область",
      // ... добавь другие, если нужно
    };

    return map[name] || name;
  };

  const getColor = (count) => {
    if (count == null) return '#f0f0f0';
    if (count > 1000) return '#7a0177';
    if (count > 500) return '#ae017e';
    if (count > 200) return '#dd3497';
    if (count > 100) return '#f768a1';
    if (count > 50) return '#fa9fb5';
    if (count > 10) return '#fcc5c0';
    if (count ==2) return 'black'
    return '#feebe2';
  };

  // ✅ Проверяем, что regionStats загружен
  const style = (feature) => {
    if (loading) return {}; // Если загрузка — не раскрашиваем

    const geoName = feature.properties.name;
    const regionName = normalizeName(geoName);

    console.log('GeoJSON name:', geoName);
    console.log('Normalized name:', regionName);

    const stats = regionStats[regionName];
    console.log('Stats for this name:', stats);

    const count = stats?.flightCount || 0;
    console.log('Count used for color:', count);

    return {
      fillColor: getColor(count),
      weight: 1,
      opacity: 1,
      color: '#888',
      fillOpacity: 0.8,
    };
  };

  const onEachFeature = (feature, layer) => {
    if (loading) return; // Если загрузка — не показываем popup

    const geoName = feature.properties.name;
    const regionName = normalizeName(geoName);

    console.log('onEachFeature: GeoJSON name:', geoName);
    console.log('onEachFeature: Normalized name:', regionName);

    const stats = regionStats[regionName];
    console.log('onEachFeature: Stats for this name:', stats);

    const count = stats?.flightCount || 0;
    const duration = stats?.avgDuration
      ? `Сред. длительность: ${stats.avgDuration.toFixed(1)} мин`
      : '';

    layer.bindPopup(`<b>${geoName}</b><br/>Полётов: ${count}<br/>${duration}`);
  };

  return (
    <MapContainer
      center={[60, 100]}
      zoom={3}
      style={{ height: '500px', width: '100%' }}
      minZoom={2}
    >
      <TileLayer
        url="https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png"
        attribution='&copy; <a href="https://carto.com/attributions">CARTO</a>'
      />
      { !loading && (
        <GeoJSON
          data={regionsGeoJson}
          style={style}
          onEachFeature={onEachFeature}
        />
      )}
      { loading && <div>Загрузка карты...</div> } {/* ✅ Показываем индикатор загрузки */}
    </MapContainer>
  );
};

export default MapComponent;