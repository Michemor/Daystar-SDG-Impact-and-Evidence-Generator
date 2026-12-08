import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

export default function ProjectGrowthChart({ growth }) {
  return (
    <section className="rounded-xl border border-gray-200 p-5">
      <h2 className="font-semibold text-gray-900">Projects by recorded year</h2>
      <div role="img" aria-label="Project counts by recorded year" className="mt-4 min-w-0">
        <ResponsiveContainer width="100%" height={250}>
          <AreaChart data={growth}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="year" />
            <YAxis allowDecimals={false} />
            <Tooltip />
            <Area dataKey="projects" name="Projects" stroke="#2563eb" fill="#dbeafe" dot />
          </AreaChart>
        </ResponsiveContainer>
        <ul className="sr-only">
          {growth.map(({ year, projects }) => <li key={year}>{year}: {projects} projects</li>)}
        </ul>
      </div>
    </section>
  )
}
