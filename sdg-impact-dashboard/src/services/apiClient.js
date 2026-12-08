const API_BASE_URL = import.meta.env.VITE_API_BASE_URL?.trim() || (import.meta.env.DEV ? '/api' : '')
const API_LOGGING = import.meta.env.VITE_API_LOGGING === 'true'
  || (import.meta.env.DEV && import.meta.env.VITE_API_LOGGING !== 'false')
const TOKEN_KEY = 'access_token'
const AUTH_EVENT = 'sdg-auth-change'

function tokenExpiration(token) {
  if (!token) return 0
  try {
    const payload = JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')))
    return payload.exp * 1000
  } catch {
    return 0
  }
}

export function getAccessToken() {
  const token = localStorage.getItem(TOKEN_KEY)
  return tokenExpiration(token) > Date.now() ? token : null
}

export function subscribeToAuth(listener) {
  let timer
  const schedule = () => {
    clearTimeout(timer)
    const remaining = tokenExpiration(getAccessToken()) - Date.now()
    if (remaining > 0) timer = setTimeout(listener, remaining)
  }
  const changed = () => {
    schedule()
    listener()
  }
  schedule()
  window.addEventListener(AUTH_EVENT, changed)
  window.addEventListener('storage', changed)
  return () => {
    clearTimeout(timer)
    window.removeEventListener(AUTH_EVENT, changed)
    window.removeEventListener('storage', changed)
  }
}

export function clearTokens() {
  localStorage.removeItem(TOKEN_KEY)
  window.dispatchEvent(new Event(AUTH_EVENT))
}

function getApiBase() {
  if (!API_BASE_URL) throw new Error('Set VITE_API_BASE_URL to the deployed API URL.')
  let url
  try {
    url = new URL(API_BASE_URL, window.location.origin)
  } catch {
    throw new Error('VITE_API_BASE_URL must be /api or an absolute API URL ending in /api.')
  }
  if (!/^https?:$/.test(url.protocol) || url.username || url.password || url.search || url.hash
    || (API_BASE_URL !== '/api' && !/^https?:\/\//i.test(API_BASE_URL))
    || !url.pathname.replace(/\/+$/, '').endsWith('/api')) {
    throw new Error('VITE_API_BASE_URL must be /api or an absolute API URL ending in /api.')
  }
  return url.href.replace(/\/+$/, '')
}

if (API_LOGGING) {
  try {
    console.info('[SDG API] Configured', { base: getApiBase(), mode: import.meta.env.MODE })
  } catch (error) {
    console.warn('[SDG API] Configuration error', error.message)
  }
}

async function request(path, { data, authenticated = false } = {}) {
  const url = `${getApiBase()}${path}`
  const token = authenticated ? getAccessToken() : null
  if (authenticated && !token) throw new Error('Please sign in to continue.')

  const headers = {}
  if (data) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`
  const method = data ? 'POST' : 'GET'
  const endpoint = url.split('?')[0]
  const started = performance.now()
  if (API_LOGGING) console.info('[SDG API] Request', { method, endpoint })
  let response
  try {
    response = await fetch(url, {
      headers,
      method,
      body: data ? JSON.stringify(data) : undefined,
      signal: AbortSignal.timeout(15000),
    })
  } catch (error) {
    if (API_LOGGING) console.warn('[SDG API] Connection failed', {
      method, endpoint, durationMs: Math.round(performance.now() - started), reason: error.name,
    })
    throw new Error(error.name === 'TimeoutError'
      ? 'The API did not respond within 15 seconds.'
      : 'Cannot reach the API. Check that Django is running and that the API URL and CORS settings are correct.')
  }

  const jsonResponse = response.headers.get('content-type')?.includes('json')
  if (API_LOGGING) {
    const log = response.ok && jsonResponse ? console.info : console.warn
    log('[SDG API] Response', {
      method, endpoint, status: response.status, durationMs: Math.round(performance.now() - started),
      requestId: response.headers.get('X-Request-ID'), json: Boolean(jsonResponse),
    })
  }

  if (!response.ok) {
    if (authenticated && response.status === 401 && localStorage.getItem(TOKEN_KEY) === token) clearTokens()
    const error = await response.json().catch(() => ({}))
    const fieldError = Object.values(error).find(Array.isArray)
    throw new Error(error.detail || fieldError?.[0] || `The API returned HTTP ${response.status}.`)
  }

  if (!jsonResponse) {
    throw new Error('The URL returned a webpage instead of API data. Check VITE_API_BASE_URL and the Vite proxy.')
  }
  return response.json().catch(() => { throw new Error('The API returned invalid JSON.') })
}

export async function login(username, password) {
  const { access } = await request('/token/', { data: { username, password } })
  localStorage.setItem(TOKEN_KEY, access)
  window.dispatchEvent(new Event(AUTH_EVENT))
}

export const register = (username, password) => request('/accounts/register/', { data: { username, password } })
export const verifyAccount = () => request('/accounts/me/', { authenticated: true })

function toActivity(record, type) {
  const sdgs = record.sdg_classifications.map(goal => ({
    id: goal.sdg, number: goal.sdg, code: `SDG ${goal.sdg}`, title: goal.sdg_name,
    reviewed: goal.is_validated, evidence: goal.evidence,
  }))
  return {
    ...record,
    recordId: record.id,
    id: `${type.toLowerCase()}:${record.id}`,
    publication_type: record.type,
    activity_type: type,
    activity_type_display: type,
    type: type.toLowerCase(),
    description: record.abstract,
    date_created: record.date || record.created_at,
    department: record.department_name ? { name: record.department_name } : null,
    lead_author_detail: record.lead_author_name ? { username: record.lead_author_name } : null,
    sdgs,
    status: record.status === 'ongoing' ? 'Active' : record.status === 'completed' ? 'Completed' : undefined,
    sdg_impacts: sdgs.map(sdg => ({ sdg_goal: sdg })),
  }
}

function impactPath(type) {
  return type === 'publication' ? '/publications/' : '/projects/'
}

export async function fetchImpactPage(type, params = '') {
  const path = impactPath(type)
  const response = await request(params ? `${path}?${params}` : path)
  const label = type === 'publication' ? 'Publication' : 'Project'
  return { ...response, results: response.results.map(record => toActivity(record, label)) }
}

export async function fetchImpactRecord(type, id) {
  const record = await request(`${impactPath(type)}${id}/`)
  return toActivity(record, type === 'publication' ? 'Publication' : 'Project')
}

export async function fetchDashboardSummary() {
  const summary = await request('/analytics/overall/')
  if (!Array.isArray(summary?.sdgs) || !Array.isArray(summary?.project_growth)) {
    if (API_LOGGING) console.warn('[SDG API] Unexpected dashboard response format')
    throw new Error('The API is responding, but its dashboard data format is outdated. Restart Django from this checkout and apply migrations.')
  }
  return summary
}

export const classifyActivity = (title, description) =>
  request('/submissions/preview/', { data: { title, description }, authenticated: true })

export const submitActivityWithClassification = data =>
  request('/submissions/', { data, authenticated: true })
