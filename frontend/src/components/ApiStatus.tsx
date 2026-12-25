import { useHealth } from '../api/health'

type Tone = 'ok' | 'warn' | 'down' | 'pending'

const DOT: Record<Tone, string> = {
  ok: 'bg-emerald-500',
  warn: 'bg-amber-500',
  down: 'bg-red-500',
  pending: 'bg-slate-400',
}

/** Compact API status. The label carries the meaning; the dot is decoration. */
export function ApiStatus() {
  const { data, isPending, isError } = useHealth()

  let tone: Tone = 'pending'
  let label = 'Checking API…'
  if (isError) {
    tone = 'down'
    label = 'API unreachable'
  } else if (data) {
    tone = data.status === 'ok' ? 'ok' : 'warn'
    label = data.status === 'ok' ? 'API healthy' : 'API degraded'
    // Hosted demo runs without Postgres/RabbitMQ on purpose; say so instead of alarming.
    if (data.mode === 'demo') label = 'API healthy (demo mode)'
  } else if (!isPending) {
    tone = 'down'
    label = 'API unreachable'
  }

  return (
    <p role="status" className="flex items-center gap-2 text-sm text-slate-600">
      <span aria-hidden="true" className={`h-2.5 w-2.5 rounded-full ${DOT[tone]}`} />
      {label}
    </p>
  )
}
