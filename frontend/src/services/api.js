import axios from 'axios';

// URL de base de l'API
const API_BASE_URL = 'http://localhost:8000/api/v1';

// Instance axios configurée
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// ═══════════════════════════════════════════════════════
// MENU
// ═══════════════════════════════════════════════════════

export const getMenu = async () => {
  const response = await api.get('/menu');
  return response.data;
};

// ═══════════════════════════════════════════════════════
// COMMANDES
// ═══════════════════════════════════════════════════════

export const createOrder = async (tableUuid, items) => {
  const response = await api.post('/orders', {
    table_uuid: tableUuid,
    items: items,
  });
  return response.data;
};

export const getOrder = async (orderId) => {
  const response = await api.get(`/orders/${orderId}`);
  return response.data;
};
