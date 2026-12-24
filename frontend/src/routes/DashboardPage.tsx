import { Link } from 'react-router'
import { useScore, type FactorResult } from '../api/credit'
import { EstimateNotice } from '../components/EstimateNotice'
import { usePersona } from '../components/persona'
import { QueryStatus } from '../components/QueryStatus'
import { ScoreGauge } from '../components/ScoreGauge'
import { formatPercent } from '../lib/format'

const RATING_STYLE: Record<string, string> = {
  Excellent: 'bg-emerald-100 text-emerald-800',
  Good: 'bg-green-100 text-green-800',
  Fair: 'bg-amber-100 text-amber-800',
  Poor: 'bg-red-100 text-red-800',
}

function FactorCard({ factor }: { factor: FactorResult }) {
  const fraction = factor.max_points ? factor.points / factor.max_points : 0
  return (
    <li className="rounded-lg border border-slate-200 bg-white p-4">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h3 className="font-medium">
          {factor.label}{' '}
          <span className="text-xs font-normal text-slate-500">{formatPercent(factor.weight)} of score</span>
        </h3>
        <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${RATING_STYLE[factor.rating] ?? ''}`}>
          {factor.rating}
        </span>
      </div>
      <div
        className="mt-3 h-2 rounded-full bg-slate-100"
        role="meter"
        aria-label={`${factor.label} points`}
        aria-valuemin={0}
        aria-valuemax={factor.max_points}
        aria-valuenow={factor.points}
      >
        <div className="h-2 rounded-full bg-indigo-500" style={{ width: `${fraction * 100}%` }} />
      </div>
      <p className="mt-1 text-xs text-slate-500">
        {factor.points} of {factor.max_points} points
      </p>
      <p className="mt-2 text-sm">{factor.summary}</p>
      <p className="mt-1 text-sm text-slate-600">Tip: {factor.tip}</p>
    </li>
  )
}

export function DashboardPage() {
  const { personaId } = usePersona()
  const { data, isPending, error, refetch } = useScore(personaId)

  return (
    <div className="max-w-4xl space-y-6">
      <h1 className="text-2xl font-semibold">Dashboard</h1>
      <EstimateNotice />
      <QueryStatus isPending={isPending} error={error} onRetry={() => void refetch()} />
      {data && (
        <>
          <section className="flex flex-col items-center gap-4 rounded-lg border border-slate-200 bg-white p-6 sm:flex-row sm:gap-8">
            <ScoreGauge score={data.score} band={data.band} />
            <p className="text-sm text-slate-600">
              Your estimate is 300 plus the points earned on the five factors below. The weakest
              factors are where the{' '}
              <Link to="/action-plan" className="text-indigo-700 underline">
                action plan
              </Link>{' '}
              focuses.
            </p>
          </section>
          <section aria-labelledby="factors-heading">
            <h2 id="factors-heading" className="mb-3 text-lg font-medium">
              What makes up your score
            </h2>
            <ul className="grid gap-4 md:grid-cols-2">
              {data.factors.map((f) => (
                <FactorCard key={f.key} factor={f} />
              ))}
            </ul>
          </section>
        </>
      )}
    </div>
  )
}
