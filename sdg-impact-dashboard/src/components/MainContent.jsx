import { lazy, Suspense } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import OverviewClassificationCharts from './OverviewClassificationCharts'
import RecentProjectsTable from './RecentProjectsTable'
import { dashboardSummaryQuery, recentImpactQuery } from '../services/dashboardQueries'

const ProjectGrowthChart = lazy(() => import('./ProjectGrowthChart'))

export default function MainContent() {
  const summary = useQuery(dashboardSummaryQuery)
  const projects = useQuery(recentImpactQuery('project'))
  const publications = useQuery(recentImpactQuery('publication'))

  return (
    <div className="mx-auto max-w-6xl py-3 sm:py-6">
      <div className="rounded-xl bg-white p-4 shadow-sm sm:p-6">
        <h1 className="text-3xl font-bold text-blue-600">SDG Impact Dashboard</h1>
        <p className="mt-2 text-gray-600">Explore published research and projects by Sustainable Development Goal.</p>
        {summary.data ? <DashboardMetrics summary={summary.data} /> :
          summary.isError ? <SectionError label="Dashboard data could not be loaded." query={summary} /> :
            <OverviewLoader />}
        <RecentPublications query={publications} />
        {summary.data?.project_growth.length > 0 && (
          <Suspense fallback={<p role="status" className="my-4">Loading project chart...</p>}>
            <ProjectGrowthChart growth={summary.data.project_growth} />
          </Suspense>
        )}
        <RecentProjects query={projects} />
      </div>
    </div>
  )
}

function OverviewLoader() {
  return (
    <div role="status" className="mt-6">
      <span className="sr-only">Loading dashboard data...</span>
      <div aria-hidden="true" className="space-y-6 motion-safe:animate-pulse">
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          {Array.from({ length: 4 }, (_, index) => (
            <div key={index} className="space-y-3 rounded-xl border border-blue-100 bg-blue-50 p-4">
              <div className="h-4 w-24 max-w-full rounded bg-blue-100" />
              <div className="h-8 w-12 rounded bg-blue-100" />
            </div>
          ))}
        </div>
        <div className="grid gap-4 lg:grid-cols-2">
          <div className="min-h-64 space-y-4 rounded-xl border border-gray-200 p-5">
            <div className="h-5 w-48 max-w-full rounded bg-gray-200" />
            {[90, 75, 60, 45, 35].map(width => (
              <div key={width} className="h-3 rounded-full bg-blue-100" style={{ width: `${width}%` }} />
            ))}
          </div>
          <div className="min-h-64 space-y-4 rounded-xl border border-gray-200 p-5">
            <div className="h-5 w-48 max-w-full rounded bg-gray-200" />
            <div className="mt-6 h-36 w-36 rounded-full border-[20px] border-blue-100" />
          </div>
        </div>
      </div>
    </div>
  )
}

function DashboardMetrics({ summary }) {
  const metrics = [
    ['Projects', summary.total_projects],
    ['Publications', summary.total_publications],
    ['SDGs with tagged records', summary.active_sdgs],
    ['Contributing departments', summary.active_departments],
  ]

  return (
    <>
      <dl className="my-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
        {metrics.map(([name, count]) => (
          <div key={name} className="rounded-xl border border-blue-100 bg-blue-50 p-4">
            <dt className="text-sm font-medium text-blue-800">{name}</dt>
            <dd className="mt-1 text-3xl font-bold text-blue-950">{count.toLocaleString()}</dd>
          </div>
        ))}
      </dl>
      <OverviewClassificationCharts summary={summary} />
    </>
  )
}

function SectionError({ label, query }) {
  return (
    <div role="alert" className="my-4 rounded-lg bg-red-50 p-4 text-red-800">
      <p>{label} {query.error.message}</p>
      <button type="button" className="mt-2 underline" disabled={query.isFetching}
        onClick={() => query.refetch()}>Try again</button>
    </div>
  )
}

function RecentPublications({ query }) {
  return (
    <section className="mb-6 rounded-xl border border-gray-200 p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold text-gray-900">Recent publications</h2>
        <Link to="/projects?tab=publications" className="text-blue-700 underline">Browse publications</Link>
      </div>
      {query.isError ? <SectionError label="Recent publications could not be loaded." query={query} /> :
        !query.data ? <p role="status" className="mt-3 text-sm text-gray-600">Loading recent publications...</p> :
          query.data.results.length ? (
            <ul className="mt-2 divide-y divide-gray-200">
              {query.data.results.map(publication => (
                <li key={publication.id} className="py-3">
                  <h3 className="font-medium text-gray-900">{publication.title}</h3>
                  <p className="mt-1 text-sm text-gray-600">
                    {[publication.lead_author_name, publication.year].filter(Boolean).join(' · ')}
                  </p>
                  <p className="mt-1 text-sm text-blue-800">
                    {publication.sdgs.map(goal => goal.code).join(', ') || 'No SDG tags recorded'}
                  </p>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-3 text-sm text-gray-600">No published articles are available yet.</p>
          )}
    </section>
  )
}

function RecentProjects({ query }) {
  return (
    <section className="mt-6">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold">Recent projects</h2>
        <Link to="/projects" className="text-blue-700 underline">Browse projects</Link>
      </div>
      {query.isError ? <SectionError label="Recent projects could not be loaded." query={query} /> :
        query.data ? <RecentProjectsTable activities={query.data.results} /> :
          <p role="status" className="text-sm text-gray-600">Loading recent projects...</p>}
    </section>
  )
}
