import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import ExportButtons from '../components/ExportButtons'
import { dashboardSummaryQuery } from '../services/dashboardQueries'

export default function ReportsPage({ analysis = false }) {
  const { data: summary, error, refetch, isFetching } = useQuery(dashboardSummaryQuery)

  const totals = summary && {
    projects: summary.total_projects,
    publications: summary.total_publications,
    departments: summary.active_departments,
    researchers: summary.total_researchers,
  }
  const goals = summary?.sdgs.map(goal => ({
    ...goal,
    code: `SDG ${goal.id}`,
    projectCount: goal.project_count,
    publicationCount: goal.publication_count,
  })) ?? []

  return (
    <div className="mx-auto max-w-6xl py-3 sm:py-6">
      <div className="rounded-xl bg-white p-4 shadow-sm sm:p-6">
        <header className="mb-6 flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-blue-700">{analysis ? 'SDG Analysis' : 'SDG Impact Reports'}</h1>
            <p className="mt-1 text-sm text-gray-600">Browse published projects and publications by SDG.</p>
          </div>
          {!analysis && <ExportButtons summary={{ totals, sdgs: goals }} disabled={!summary} />}
        </header>
        {error ? (
          <div role="alert" className="rounded bg-red-50 p-4 text-red-800">
            <p>{error.message}</p>
            <button className="mt-2 underline" disabled={isFetching} onClick={() => refetch()}>Try again</button>
          </div>
        ) : !summary ? (
          <p role="status">Loading SDG data...</p>
        ) : (
          <>
            <dl className="mb-6 grid grid-cols-2 gap-4 md:grid-cols-4">
              {Object.entries(totals).map(([label, value]) => (
                <div key={label} className="rounded-lg border border-blue-100 bg-blue-50 p-4">
                  <dt className="capitalize text-blue-800">{label}</dt>
                  <dd className="text-2xl font-bold text-blue-950">{value.toLocaleString()}</dd>
                </div>
              ))}
            </dl>
            <section aria-label="Sustainable Development Goals" className="grid gap-3 md:grid-cols-2">
              {goals.map(goal => (
                <article key={goal.id} className="rounded-lg border border-gray-200 p-4">
                  <h2 className="flex items-center gap-2 font-semibold text-gray-900">
                    <span className="h-3 w-3 shrink-0 rounded-full" style={{ backgroundColor: goal.color }} />
                    {goal.code} {goal.title}
                  </h2>
                  <p className="mt-2 text-sm text-gray-600">{goal.description}</p>
                  <div className="mt-3 flex flex-wrap gap-4 text-sm text-blue-700">
                    <Link className="underline" to={`/projects?sdg=${goal.id}`}>{goal.projectCount} projects</Link>
                    <Link className="underline" to={`/projects?tab=publications&sdg=${goal.id}`}>{goal.publicationCount} publications</Link>
                  </div>
                </article>
              ))}
            </section>
          </>
        )}
      </div>
    </div>
  )
}
