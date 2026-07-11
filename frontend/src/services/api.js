const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api'

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  })

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({ detail: 'Request failed' }))
    throw new Error(errorBody.detail || 'Request failed')
  }

  if (response.status === 204) {
    return null
  }

  return response.json()
}

export const api = {
  listHcps: (query = '') => request(`/hcps${query ? `?q=${encodeURIComponent(query)}` : ''}`),
  getHcp: (id) => request(`/hcps/${id}`),
  createHcp: (payload) => request('/hcps', { method: 'POST', body: JSON.stringify(payload) }),
  updateHcp: (id, payload) => request(`/hcps/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  createInteraction: (hcpId, payload) =>
    request(`/hcps/${hcpId}/interactions`, { method: 'POST', body: JSON.stringify(payload) }),
  listTasks: () => request('/tasks'),
  updateTask: (taskId, payload) =>
    request(`/tasks/${taskId}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  askAssistant: (payload) => request('/assistant/chat', { method: 'POST', body: JSON.stringify(payload) }),
}

