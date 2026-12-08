import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import RecordDetail from '../components/RecordDetail'
import { fetchImpactPage } from '../services/apiClient'

const publicationTypes = {
  journal: 'Journal article', conference: 'Conference paper', book: 'Book or chapter',
  thesis: 'Thesis', other: 'Other',
}

export default function Projects() {
  const [params, setParams] = useSearchParams()
  const type = params.get('tab') === 'publications' ? 'publication' : 'project'
  const [record, setRecord] = useState(null)
  const isPublication = type === 'publication'
  const query = new URLSearchParams(params)
  query.delete('tab')
  const queryString = query.toString()

  function applyFilters(event) {
    event.preventDefault()
    const next = new URLSearchParams(isPublication ? { tab: 'publications' } : {})
    for (const [name, value] of new FormData(event.currentTarget)) {
      if (value.trim()) next.set(name, value.trim())
    }
    setParams(next)
  }

  function goToPage(page) {
    setParams(previous => {
      const next = new URLSearchParams(previous)
      next.set('page', page)
      return next
    })
  }

  return (
    <main className="mx-auto max-w-6xl px-4 py-6">
      <div className="rounded-xl bg-white p-6 shadow-sm">
        <h1 className="text-2xl font-bold text-gray-900">Projects and Publications</h1>
        <div className="my-5 flex gap-4 border-b border-gray-200">
          {['Projects', 'Publications'].map(label => (
            <button key={label} aria-pressed={isPublication === (label === 'Publications')}
              className="px-3 py-2 text-sm aria-pressed:border-b-2 aria-pressed:border-blue-700 aria-pressed:text-blue-700"
              onClick={() => {
                const next = new URLSearchParams()
                if (label === 'Publications') next.set('tab', 'publications')
                if (params.has('sdg')) next.set('sdg', params.get('sdg'))
                setParams(next)
              }}>
              {label}
            </button>
          ))}
        </div>
        <form key={`${type}:${[...query.entries()].filter(([name]) => name !== 'page').join('|')}`}
          onSubmit={applyFilters} className="mb-5 flex flex-wrap items-end gap-3">
          <label className="text-sm">Search
            <input name="search" type="search" defaultValue={params.get('search') ?? ''}
              className="mt-1 block rounded border border-gray-400 p-2" />
          </label>
          <label className="text-sm">Year
            <input name="year" type="number" min="1" max="9999" defaultValue={params.get('year') ?? ''}
              className="mt-1 block w-24 rounded border border-gray-400 p-2" />
          </label>
          <label className="text-sm">SDG
            <select name="sdg" defaultValue={params.get('sdg') ?? ''} className="mt-1 block rounded border border-gray-400 p-2">
              <option value="">All goals</option>
              {Array.from({ length: 17 }, (_, index) => <option key={index} value={index + 1}>SDG {index + 1}</option>)}
            </select>
          </label>
          <label className="text-sm">{isPublication ? 'Type' : 'Status'}
            <select name={isPublication ? 'type' : 'status'}
              defaultValue={params.get(isPublication ? 'type' : 'status') ?? ''}
              className="mt-1 block rounded border border-gray-400 p-2">
              <option value="">All</option>
              {Object.entries(isPublication ? publicationTypes : { ongoing: 'Ongoing', completed: 'Completed' })
                .map(([value, label]) => <option key={value} value={value}>{label}</option>)}
            </select>
          </label>
          <button className="rounded bg-blue-700 px-4 py-2 text-white">Apply filters</button>
        </form>
        <CatalogResults key={`${type}?${queryString}`} type={type} query={queryString}
          page={Number(params.get('page') || 1)} goToPage={goToPage} onSelect={setRecord} />
        {record && <RecordDetail record={record} onClose={() => setRecord(null)} />}
      </div>
    </main>
  )
}

function CatalogResults({ type, query, page, goToPage, onSelect }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [attempt, setAttempt] = useState(0)
  useEffect(() => {
    let active = true
    fetchImpactPage(type, query)
      .then(result => { if (active) setData(result) })
      .catch(failure => { if (active) setError(failure.message) })
    return () => { active = false }
  }, [type, query, attempt])

  if (error) return <div role="alert" className="rounded bg-red-50 p-4 text-red-800">
    <p>{error}</p>
    <button className="mt-2 underline" onClick={() => { setError(''); setAttempt(attempt + 1) }}>Try again</button>
  </div>
  if (!data) return <p role="status">Loading records...</p>
  if (!data.results.length) return <p>No published records match these filters.</p>

  return (
    <>
      <p className="mb-3 text-sm text-gray-600">{data.count.toLocaleString()} results</p>
      <div className="overflow-x-auto rounded-lg border border-gray-200">
        <table className="w-full text-left text-sm">
          <thead className="bg-gray-50">
            <tr>{['Title', 'Author', 'Year', 'Type or status', 'SDGs'].map(label =>
              <th key={label} scope="col" className="p-3">{label}</th>)}</tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {data.results.map(item => (
              <tr key={item.id}>
                <td className="p-3"><button onClick={() => onSelect(item)} className="text-left font-medium text-blue-700 underline">{item.title}</button></td>
                <td className="p-3">{item.lead_author_name || 'Unknown'}</td>
                <td className="p-3">{item.year ?? 'Unknown'}</td>
                <td className="p-3">{type === 'publication' ? publicationTypes[item.publication_type] : item.status}</td>
                <td className="p-3">{item.sdgs.map(goal => goal.number).join(', ') || 'Unclassified'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="mt-4 flex items-center justify-between gap-3">
        <button disabled={!data.previous} onClick={() => goToPage(page - 1)} className="rounded border px-3 py-1 disabled:opacity-50">Previous</button>
        <span>Page {page}</span>
        <button disabled={!data.next} onClick={() => goToPage(page + 1)} className="rounded border px-3 py-1 disabled:opacity-50">Next</button>
      </div>
    </>
  )
}
