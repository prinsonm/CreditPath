import { useHealth } from '../api/health'

const DEPENDENCY_LABELS: Record<string, string> = {
  database: 'PostgreSQL',
  broker: 'RabbitMQ',
  worker: 'Reminder worker',
}

export function DashboardPage() {
  const { data, isPending, isError, refetch } = useHealth()

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Dashboard</h1>
        <p className="mt-1 text-slate-600">
          Your estimated score and its five factors will appear here in M2.
        </p>
      </div>

      <section aria-labelledby="system-status" className="rounded-lg border border-slate-200 bg-white p-5">
        <h2 id="system-status" className="text-lg font-medium">
          System status
        </h2>

        {isPending && <p className="mt-3 text-sm text-slate-600">Checking services…</p>}

        {isError && (
          <div className="mt-3 text-sm">
            <p className="text-red-700">The API could not be reached.</p>
            <button
              type="button"
              onClick={() => void refetch()}
              className="mt-2 rounded-md border border-slate-300 px-3 py-1.5"
            >
              Try again
            </button>
          </div>
        )}

        {data && (
          <>
            <p className="mt-2 text-sm text-slate-600">
              API version {data.version}, status <strong>{data.status}</strong>
            </p>
            <ul className="mt-3 divide-y divide-slate-100">
              {Object.entries(data.dependencies).map(([name, dep]) => (
                <li key={name} className="flex flex-wrap justify-between gap-2 py-2 text-sm">
                  <span>{DEPENDENCY_LABELS[name] ?? name}</span>
                  <span className={dep.ok ? 'text-emerald-700' : 'text-red-700'}>
                    {dep.ok ? 'OK' : 'Problem'}: {dep.detail}
                  </span>
                </li>
              ))}
            </ul>
          </>
        )}
      </section>
    </div>
  )
}
