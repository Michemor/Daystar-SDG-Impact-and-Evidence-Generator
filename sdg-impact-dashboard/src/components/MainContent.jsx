import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import OverviewClassificationCharts from './OverviewClassificationCharts'
import RecentProjectsTable from './RecentProjectsTable'
import { fetchDashboardSummary, fetchImpactPage } from '../services/apiClient'

export default function MainContent() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    let active = true
    Promise.all([fetchDashboardSummary(), fetchImpactPage('project'), fetchImpactPage('publication')])
      .then(([summary, projects, publications]) => {
        if (active) setData({ summary, projects: projects.results, publications: publications.results })
      })
      .catch(failure => { if (active) setError(failure.message) })
    return () => { active = false }
  }, [attempt])

  return (
    <main className="mx-auto max-w-6xl px-4 py-6">
      <div className="rounded-xl bg-white p-6 shadow-sm">
        <h1 className="text-3xl font-bold text-blue-600">SDG Impact Dashboard</h1>
        <p className="mt-2 text-gray-600">Explore published research and projects by Sustainable Development Goal.</p>
        {error ? (
          <div role="alert" className="mt-6 rounded-lg bg-red-50 p-4 text-red-800">
            <p>Dashboard data could not be loaded. {error}</p>
            <button className="mt-2 underline" onClick={() => { setError(''); setAttempt(attempt + 1) }}>Try again</button>
          </div>
        ) : !data ? (
          <OverviewLoader />
        ) : (
          <DashboardMetrics {...data} />
        )}
      </div>
    </main>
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

function DashboardMetrics({ summary, projects, publications }) {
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
      <section className="mb-6 rounded-xl border border-gray-200 p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-lg font-semibold text-gray-900">Recent publications</h2>
          <Link to="/projects?tab=publications" className="text-blue-700 underline">Browse publications</Link>
        </div>
        {publications.length ? (
          <ul className="mt-2 divide-y divide-gray-200">
            {publications.slice(0, 5).map(publication => (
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
      {summary.project_growth.length > 0 && (
        <section className="rounded-xl border border-gray-200 p-5">
          <h2 className="font-semibold text-gray-900">Projects by recorded year</h2>
          <div role="img" aria-label="Project counts by recorded year" className="mt-4 min-w-0">
            <ResponsiveContainer width="100%" height={250}>
              <AreaChart data={summary.project_growth}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="year" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Area dataKey="projects" name="Projects" stroke="#2563eb" fill="#dbeafe" dot />
              </AreaChart>
            </ResponsiveContainer>
            <ul className="sr-only">
              {summary.project_growth.map(({ year, projects }) => <li key={year}>{year}: {projects} projects</li>)}
            </ul>
          </div>
        </section>
      )}
      {projects.length > 0 && (
        <section className="mt-6">
          <div className="mb-3 flex items-center justify-between gap-3">
            <h2 className="text-lg font-semibold">Recent projects</h2>
            <Link to="/projects" className="text-blue-700 underline">Browse projects</Link>
          </div>
          <RecentProjectsTable activities={projects} />
        </section>
      )}
    </>
  )
}
