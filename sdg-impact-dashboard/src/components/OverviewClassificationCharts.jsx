import { Link } from 'react-router-dom'

export default function OverviewClassificationCharts({ summary }) {
  const goals = summary.sdgs.filter(goal => goal.publication_count > 0)
    .sort((a, b) => b.publication_count - a.publication_count || a.id - b.id)
  const topGoals = goals.slice(0, 6)
  const coverage = summary.publication_classification

  return (
    <div className="mb-6 grid gap-4 lg:grid-cols-2">
      <section className="rounded-xl border border-gray-200 p-5" aria-labelledby="publication-goals">
        <h2 id="publication-goals" className="text-lg font-semibold text-gray-900">Top SDGs by publications</h2>
        <p className="mt-1 text-sm text-gray-600">Published articles may contribute to more than one goal.</p>
        {topGoals.length ? (
          <ul className="mt-5 space-y-3">
            {topGoals.map(goal => (
              <li key={goal.id}>
                <Link to={`/projects?tab=publications&sdg=${goal.id}`}
                  className="mb-1 flex items-baseline justify-between gap-2 text-sm">
                  <span className="font-medium text-blue-800 underline underline-offset-2">SDG {goal.id} · {goal.title}</span>
                  <span className="shrink-0 tabular-nums text-gray-700" aria-label={`${goal.publication_count} publications`}>
                    {goal.publication_count}
                  </span>
                </Link>
                <div aria-hidden="true" className="h-2 rounded-full bg-blue-50">
                  <div className="h-full rounded-full bg-blue-600"
                    style={{ width: `${goal.publication_count / topGoals[0].publication_count * 100}%` }} />
                </div>
              </li>
            ))}
          </ul>
        ) : <p className="mt-5 text-sm text-gray-600">No published articles have SDG tags yet.</p>}
        <Link to="/sdg-analysis" className="mt-5 inline-block text-sm text-blue-700 underline">Explore all SDGs</Link>
      </section>
      <section className="rounded-xl border border-gray-200 p-5" aria-labelledby="classification-coverage">
        <h2 id="classification-coverage" className="text-lg font-semibold text-gray-900">Publication classification coverage</h2>
        <p className="mt-1 text-sm text-gray-600">Each published article is counted once.</p>
        {coverage && summary.total_publications > 0
          ? <ClassificationCoverage coverage={coverage} total={summary.total_publications} />
          : <p className="mt-5 text-sm text-gray-600">{summary.total_publications
            ? 'Classification coverage is unavailable from the current API.'
            : 'No published articles to summarize yet.'}</p>}
      </section>
    </div>
  )
}

function ClassificationCoverage({ coverage, total }) {
  const segments = [
    { label: 'At least one staff-reviewed tag', count: coverage.reviewed, color: '#1d4ed8' },
    { label: 'Suggested tags only', count: coverage.suggested_only, color: '#148579' },
    { label: 'No SDG tags', count: coverage.untagged, color: '#94a3b8' },
  ]
  const stops = segments.map(({ color, count }, index) => {
    const start = segments.slice(0, index).reduce((sum, segment) => sum + segment.count, 0)
    return `${color} ${start / total * 100}% ${(start + count) / total * 100}%`
  })

  return (
    <div className="mt-6 flex flex-wrap items-center gap-5">
      <div aria-hidden="true" className="grid h-36 w-36 shrink-0 place-items-center rounded-full"
        style={{ background: `conic-gradient(${stops.join(', ')})` }}>
        <div className="grid h-26 w-26 place-content-center rounded-full bg-white text-center">
          <span className="text-2xl font-bold tabular-nums text-gray-900">{total}</span>
          <span className="text-xs text-gray-600">publications</span>
        </div>
      </div>
      <ul className="min-w-0 flex-1 space-y-3 text-sm text-gray-700">
        {segments.map(({ label, count, color }) => (
          <li key={label} className="flex items-start justify-between gap-3">
            <span className="flex items-baseline gap-2">
              <span aria-hidden="true" className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ backgroundColor: color }} />
              {label}
            </span>
            <span className="shrink-0 font-semibold tabular-nums">{count} <span className="font-normal">({Math.round(count / total * 100)}%)</span></span>
          </li>
        ))}
      </ul>
    </div>
  )
}
