import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import RecentProjectsTable from './RecentProjectsTable'
import { fetchDashboardSummary, fetchImpactPage } from '../services/apiClient'

export default function MainContent() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    let active = true
    Promise.all([fetchDashboardSummary(), fetchImpactPage('project')])
      .then(([summary, projects]) => { if (active) setData({ summary, projects: projects.results }) })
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
          <p role="status" className="mt-6 text-gray-600">Loading dashboard data...</p>
        ) : (
          <DashboardMetrics {...data} />
        )}
      </div>
    </main>
  )
}

function DashboardMetrics({ summary, projects }) {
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
      <section className="rounded-xl border border-gray-200 p-5">
        <h2 className="font-semibold text-gray-900">Projects by recorded year</h2>
        {summary.project_growth.length ? (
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
        ) : <p className="mt-3 text-sm text-gray-600">No project years have been recorded yet.</p>}
      </section>
      <section className="mt-6">
        <div className="mb-3 flex items-center justify-between gap-3">
          <h2 className="text-lg font-semibold">Recent projects</h2>
          <Link to="/projects" className="text-blue-700 underline">Browse projects</Link>
        </div>
        <RecentProjectsTable activities={projects} />
      </section>
    </>
  )
}
