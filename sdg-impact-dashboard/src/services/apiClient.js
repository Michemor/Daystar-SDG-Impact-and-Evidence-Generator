
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL
  || (import.meta.env.DEV ? '/api' : '')

const getApiUrl = (path) => {
  if (!API_BASE_URL) {
    throw new Error('Set VITE_API_BASE_URL to the deployed API URL.')
  }
  return `${API_BASE_URL.replace(/\/+$/, '')}${path.startsWith('/') ? path : `/${path}`}`
}


// Token state (sync with localStorage)

export const setTokens = (access) => {
  if (access) localStorage.setItem('access_token', access);
};

export const clearTokens = () => {
  localStorage.removeItem('access_token');
};

export const login = async (username, password) => {
  const response = await fetch(getApiUrl('/token/'), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password })
  });
  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}));
    const message = errorBody?.detail || 'Login failed.';
    throw new Error(message);
  }
  const { access } = await response.json();
  setTokens(access);
  return { access };
};

const request = async (path, options = {}) => {
  const headers = {
    'Content-Type': 'application/json',
    ...options.headers,
  }
  // Inject Authorization header if token exists
  const token = localStorage.getItem('access_token');
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(getApiUrl(path), {
    ...options,
    headers,
  })

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}))
    const message = errorBody?.message || 'Failed to load data from the server.'
    throw new Error(message)
  }

  return response.json()
}

// export const isAuthenticated = () => false


// ============ Activities (with mock data fallback) =============

export const fetchActivities = async (type = null) => {
  const params = type ? `?activity_type=${type}` : ''
  const response = await request(`/activities/${params}`)
  return response
}

export const fetchProjects = async () => {
  return await fetchActivities('Project')
}

export const fetchPublications = async () => {
  return await fetchActivities('Publication')
}

export const fetchActivityDetail = async (id) => {
  return await request(`/activities/${id}/`)
}

export const createActivity = async (payload) => {
  return await request('/activities/', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

// ========== SDG Goals (with mock data fallback) ==========

export const fetchSDGs = async () => {
  const response = await request('/sdg/')
  const results = response?.results || response
  return results
}

export const fetchSDGActivities = async (sdgNumber) => {
  const response = await request(`/sdg/${sdgNumber}/activities/`)
  return response
}


// use this to display SDG summary data on dashboard and SDG detail pages
export const fetchSDGSummary = async (sdgNumber) => {
  const response = await request(`/sdg/${sdgNumber}/summary/`)
  return response
}

export const fetchDashboardSummary = async () => {
  const response = await request('/reports/summary/')
  return response
}

// ========== Dashboard Stats ==========

export const fetchDashboardStats = async () => {
  const response = await request('/reports/summary/')
  return response.totals
}

// ========== Recent Data ==========

export const fetchRecentProjects = async (limit = 5) => {
  const response = await request(`/activities/?activity_type=Project&ordering=-date_created&limit=${limit}`)
  const results = response?.results || response
  return results.slice(0, limit)
}

// ========== Benchmark ==========

export const fetchBenchmarkData = async () => {
  const response = await request('/benchmark/')
  return response
}

// ========== Mock Data Fallbacks ==========


export const fetchMetadata = async () => {
  return await request('/metadata')
}

export const fetchReportSummary = async () => {
  return await request('/reports/summary')
}

export const fetchSdgDetail = async (sdgId) => {
  return await request(`/reports/sdg/${sdgId}`)
}

export const fetchRecordDetail = async (recordId) => {
  return await request(`/records/${recordId}`)
}

export const createRecord = async (payload) => {
  return await request('/records', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export const createResearcher = async (payload) => {
  return await request('/metadata/researchers', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

// ========== AI Classification ==========

export const classifyActivity = async (title, description, activity_type) => {
  // First create the activity which triggers AI classification
  const response = await request('/activities/', {
    method: 'POST',
    body: JSON.stringify({
      title,
      description,
      activity_type,
    }),
  })
  return response
}

export const submitActivityWithClassification = async (payload) => {
  try {
    return await request('/activities/', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  } catch (error) {
    console.warn('Activity submission failed:', error.message)
    throw error
  }
}
