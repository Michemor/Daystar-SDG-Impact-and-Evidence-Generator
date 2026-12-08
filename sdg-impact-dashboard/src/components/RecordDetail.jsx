import { useEffect, useRef } from 'react'
import { useQuery } from '@tanstack/react-query'
import { fetchImpactRecord } from '../services/apiClient'
import { X } from 'lucide-react'

export default function RecordDetail({ selection, onClose }) {
  const { data: record, error, isFetching, refetch } = useQuery({
    queryKey: ['impact-record', selection.type, selection.recordId],
    queryFn: () => fetchImpactRecord(selection.type, selection.recordId),
  })
  const dialog = useRef(null)

  useEffect(() => {
    const element = dialog.current
    element.showModal()
    return () => { element.close() }
  }, [])

  const source = /^https?:\/\//i.test(record?.url) ? record.url : null

  return (
    <dialog ref={dialog} aria-labelledby="record-title"
      onCancel={event => { event.preventDefault(); onClose() }}
      className="m-auto max-h-[90vh] w-[min(42rem,calc(100%-2rem))] rounded-xl p-0 shadow-xl backdrop:bg-black/50">
      <header className="flex items-start justify-between gap-4 bg-blue-700 p-5 text-white">
        <h2 id="record-title" className="text-xl font-semibold">{selection.title}</h2>
        <button type="button" onClick={onClose} aria-label="Close record" className="rounded p-1 hover:bg-white/20"><X /></button>
      </header>
      {error && !record ? (
        <div role="alert" className="p-5 text-red-800">
          <p>{error.message}</p>
          <button type="button" disabled={isFetching} className="mt-2 underline" onClick={() => refetch()}>Try again</button>
        </div>
      ) : !record ? <p role="status" className="p-5">Loading record details...</p> : (
        <div className="space-y-5 p-5">
          <p className="text-gray-700">{record.description || 'No abstract or description available.'}</p>
          <dl className="grid grid-cols-2 gap-3 text-sm">
            {[
              ['Author', record.lead_author_name],
              ['Year', record.year],
              ['Department', record.department?.name],
              ['DOI', record.doi],
            ].filter(([, value]) => value).map(([label, value]) => (
              <div key={label}>
                <dt className="text-gray-600">{label}</dt>
                <dd className="break-words font-medium">{value}</dd>
              </div>
            ))}
          </dl>
          {source && <a href={source} className="text-sm font-medium text-blue-700 underline" target="_blank" rel="noreferrer">
            View original source
          </a>}
          <section aria-label="SDG classifications">
            <h3 className="mb-2 font-semibold">SDG classifications</h3>
            {record.sdgs.length ? <ul className="space-y-2">
              {record.sdgs.map(goal => (
                <li key={goal.id} className="rounded-lg border border-gray-200 p-3 text-sm">
                  <p className="font-medium">{goal.code} {goal.title}</p>
                  <p className="text-gray-600">{goal.reviewed ? 'Staff reviewed' : 'Suggested'}</p>
                  {goal.evidence && <p className="mt-1 text-gray-700">{goal.evidence}</p>}
                </li>
              ))}
            </ul> : <p className="text-sm text-gray-600">No SDG classifications recorded.</p>}
          </section>
        </div>
      )}
    </dialog>
  )
}
