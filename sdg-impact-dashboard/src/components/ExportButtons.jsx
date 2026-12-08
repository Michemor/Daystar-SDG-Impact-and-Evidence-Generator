import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { FileSpreadsheet, FileText } from 'lucide-react'
import useSignedIn from './useSignedIn'
import { verifyAccount } from '../services/apiClient'

function exportCsv(summary) {
  const rows = [
    ['SDG ID', 'Code', 'Title', 'Projects', 'Publications'],
    ...summary.sdgs.map(goal => [
      goal.id, goal.code, goal.title, goal.projectCount, goal.publicationCount,
    ]),
  ]
  const csv = rows.map(row => row.map(value => `"${String(value).replaceAll('"', '""')}"`).join(',')).join('\r\n')
  const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }))
  const link = document.createElement('a')
  link.href = url
  link.download = 'sdg_report.csv'
  link.click()
  setTimeout(() => URL.revokeObjectURL(url), 0)
}

async function exportPdf(summary) {
  const { jsPDF } = await import('jspdf')
  const doc = new jsPDF()
  doc.setFontSize(18)
  doc.text('Daystar University SDG Impact Report', 14, 20)
  doc.setFontSize(11)
  doc.text(`Projects: ${summary.totals.projects}   Publications: ${summary.totals.publications}`, 14, 32)

  doc.setFont(undefined, 'bold')
  doc.text('Sustainable Development Goal', 14, 46)
  doc.text('Projects', 159, 46, { align: 'right' })
  doc.text('Publications', 195, 46, { align: 'right' })
  doc.setFont(undefined, 'normal')
  summary.sdgs.forEach((goal, index) => {
    const y = 54 + index * 7
    doc.text(`${goal.id}. ${goal.title}`, 14, y)
    doc.text(String(goal.projectCount), 159, y, { align: 'right' })
    doc.text(String(goal.publicationCount), 195, y, { align: 'right' })
  })
  doc.save('sdg_impact_report.pdf')
}

export default function ExportButtons({ summary, disabled }) {
  const location = useLocation()
  const signedIn = useSignedIn()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function download(exportFile) {
    setBusy(true)
    setError('')
    try {
      await verifyAccount()
      await exportFile(summary)
    } catch (failure) {
      setError(failure.message)
    } finally {
      setBusy(false)
    }
  }

  if (!signedIn) {
    return <Link to="/login" state={{ from: location }} className="font-medium text-blue-700 underline">
      Sign in to export reports
    </Link>
  }

  return (
    <div>
      <div className="flex flex-wrap gap-3">
        <button type="button" onClick={() => download(exportCsv)} disabled={disabled || busy}
          className="inline-flex items-center gap-2 rounded-lg bg-green-600 px-4 py-2 text-white disabled:opacity-50">
          <FileSpreadsheet className="h-4 w-4" /> Export CSV
        </button>
        <button type="button" onClick={() => download(exportPdf)} disabled={disabled || busy}
          className="inline-flex items-center gap-2 rounded-lg bg-red-600 px-4 py-2 text-white disabled:opacity-50">
          <FileText className="h-4 w-4" /> Export PDF
        </button>
      </div>
      {error && <p role="alert" className="mt-2 text-sm text-red-700">{error}</p>}
    </div>
  )
}
