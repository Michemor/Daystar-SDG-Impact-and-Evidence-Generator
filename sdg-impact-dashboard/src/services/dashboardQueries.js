import { fetchDashboardSummary, fetchImpactPage } from './apiClient'

export const dashboardSummaryQuery = {
  queryKey: ['dashboard-summary'],
  queryFn: fetchDashboardSummary,
  staleTime: 30_000,
}

export function recentImpactQuery(type) {
  return {
    queryKey: ['recent-impact', type],
    queryFn: () => fetchImpactPage(type, 'view=recent'),
    staleTime: 30_000,
  }
}
