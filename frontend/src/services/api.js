// frontend/src/services/api.js
const API_BASE_URL = '/api'; // Используем прокси

// --- Существующая функция ---
export const uploadFlightFile = async (file) => {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/upload/`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    let errorData;
    try {
      errorData = await response.json();
    } catch (e) {
      throw new Error(`Ошибка ${response.status}: ${response.statusText}`);
    }
    const errorMessage = errorData.detail || `Ошибка ${response.status}`;
    throw new Error(errorMessage);
  }

  return response.json();
};

// --- НОВЫЕ функции для работы с метриками ---

/**
 * Получить базовые метрики.
 * @param {Object} params - Параметры запроса.
 * @param {number[]} [params.region_id] - ID региона для фильтрации.
 * @param {string} [params.date_from] - Начальная дата (ISO 8601).
 * @param {string} [params.date_to] - Конечная дата (ISO 8601).
 * @returns {Promise<Object>} - Объект с метриками.
 */
export const fetchBasicMetrics = async (params = {}) => {
  // Создаем URLSearchParams вручную, чтобы корректно обработать массив region_ids
  const searchParams = new URLSearchParams();
  
  // Добавляем region_ids, если они есть
  if (params.region_ids && Array.isArray(params.region_ids)) {
    params.region_ids.forEach(id => {
      searchParams.append('region_ids', id);
    });
  }
  
  // Добавляем остальные параметры
  Object.keys(params).forEach(key => {
    if (key !== 'region_ids') { // region_ids уже добавлены
      searchParams.append(key, params[key]);
    }
  });

  const queryString = searchParams.toString();
  const url = `${API_BASE_URL}/metrics/basic${queryString ? `?${queryString}` : ''}`;

  const response = await fetch(url);
  if (!response.ok) {
    let errorData;
    try {
      errorData = await response.json();
    } catch (e) {
      throw new Error(`Ошибка ${response.status}: ${response.statusText}`);
    }
    const errorMessage = errorData.detail || `Ошибка ${response.status}`;
    throw new Error(errorMessage);
  }

  return response.json();
};

/**
 * Получить количество полетов по регионам.
 * @param {Object} params - Параметры запроса.
 * @param {number[]} [params.region_ids] - Список ID регионов для фильтрации.
 * @param {string} [params.date_from] - Начальная дата (ISO 8601).
 * @param {string} [params.date_to] - Конечная дата (ISO 8601).
 * @returns {Promise<Array>} - Массив объектов {region_name, flight_count}.
 */
export const fetchFlightsPerRegion = async (params = {}) => {
  // Создаем URLSearchParams вручную, чтобы корректно обработать массив region_ids
  const searchParams = new URLSearchParams();
  
  // Добавляем region_ids, если они есть
  if (params.region_ids && Array.isArray(params.region_ids)) {
    params.region_ids.forEach(id => {
      searchParams.append('region_ids', id);
    });
  }
  
  // Добавляем остальные параметры
  Object.keys(params).forEach(key => {
    if (key !== 'region_ids') { // region_ids уже добавлены
      searchParams.append(key, params[key]);
    }
  });

  const queryString = searchParams.toString();
  const url = `${API_BASE_URL}/metrics/flights_per_region${queryString ? `?${queryString}` : ''}`;

  const response = await fetch(url);
  if (!response.ok) {
    let errorData;
    try {
      errorData = await response.json();
    } catch (e) {
      throw new Error(`Ошибка ${response.status}: ${response.statusText}`);
    }
    const errorMessage = errorData.detail || `Ошибка ${response.status}`;
    throw new Error(errorMessage);
  }

  return response.json();
};

/**
 * Получить плотность полетов по регионам.
 * @param {Object} params - Параметры запроса.
 * @param {string} [params.date_from] - Начальная дата (ISO 8601).
 * @param {string} [params.date_to] - Конечная дата (ISO 8601).
 * @returns {Promise<Array>} - Массив объектов {region_name, density_per_1000_km2}.
 */
export const fetchFlightDensity = async (params = {}) => {
  const queryParams = new URLSearchParams(params).toString();
  const url = `${API_BASE_URL}/metrics/flight_density${queryParams ? `?${queryParams}` : ''}`;

  const response = await fetch(url);
  if (!response.ok) {
    let errorData;
    try {
      errorData = await response.json();
    } catch (e) {
      throw new Error(`Ошибка ${response.status}: ${response.statusText}`);
    }
    const errorMessage = errorData.detail || `Ошибка ${response.status}`;
    throw new Error(errorMessage);
  }

  return response.json();
};

/**
 * Получить динамику полетов во времени.
 * @param {Object} params - Параметры запроса.
 * @param {string} [params.date_from] - Начальная дата (ISO 8601).
 * @param {string} [params.date_to] - Конечная дата (ISO 8601).
 * @param {string} [params.group_by] - Группировка ('day' или 'month').
 * @returns {Promise<Array>} - Массив объектов {period, flight_count}.
 */
export const fetchFlightsOverTime = async (params = {}) => {
  const queryParams = new URLSearchParams(params).toString();
  const url = `${API_BASE_URL}/metrics/flights_over_time${queryParams ? `?${queryParams}` : ''}`;

  const response = await fetch(url);
  if (!response.ok) {
    let errorData;
    try {
      errorData = await response.json();
    } catch (e) {
      throw new Error(`Ошибка ${response.status}: ${response.statusText}`);
    }
    const errorMessage = errorData.detail || `Ошибка ${response.status}`;
    throw new Error(errorMessage);
  }

  return response.json();
};

/**
 * Получить график (PNG, JPEG и т.д.).
 * @param {string} endpoint - Эндпоинт графика (например, '/reports/chart/flights_per_region').
 * @param {Object} params - Параметры запроса.
 * @param {string} [params.chart_format] - Формат графика ('png', 'jpeg', 'svg').
 * @returns {Promise<Blob>} - Бинарные данные изображения.
 */
export const fetchChart = async (endpoint, params = {}) => {
  const queryParams = new URLSearchParams(params).toString();
  // endpoint уже должен начинаться с /api
  const url = `${API_BASE_URL}${endpoint}${queryParams ? `?${queryParams}` : ''}`;

  const response = await fetch(url);
  if (!response.ok) {
    let errorData;
    try {
      errorData = await response.json();
    } catch (e) {
      throw new Error(`Ошибка ${response.status}: ${response.statusText}`);
    }
    const errorMessage = errorData.detail || `Ошибка ${response.status}`;
    throw new Error(errorMessage);
  }

  // Важно: указываем, что ожидаем blob (бинарные данные)
  return response.blob(); 
};

/**
 * Получить список регионов.
 * @returns {Promise<Array>} - Массив объектов {id, name, iso_code, ...}.
 */
export const fetchRegions = async () => {
  const response = await fetch(`${API_BASE_URL}/regions/`);
  if (!response.ok) {
    let errorData;
    try {
      errorData = await response.json();
    } catch (e) {
      throw new Error(`Ошибка ${response.status}: ${response.statusText}`);
    }
    const errorMessage = errorData.detail || `Ошибка ${response.status}`;
    throw new Error(errorMessage);
  }

  return response.json();
};