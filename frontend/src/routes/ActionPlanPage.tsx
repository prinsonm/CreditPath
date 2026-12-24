import { useActionPlan, type Action } from '../api/credit'
import { EstimateNotice } from '../components/EstimateNotice'
import { usePersona } from '../components/persona'
import { QueryStatus } from '../components/QueryStatus'
import { formatInr } from '../lib/format'

function ActionCard({ action, rank }: { action: Action; rank: number }) {
  return (
    <li className="rounded-lg border border-slate-200 bg-white p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <h3 className="font-medium">
          <span className="mr-2 text-slate-400">{rank}.</span>
          {action.title}
        </h3>
        <span className="rounded-full bg-emerald-100 px-3 py-1 text-sm font-semibold text-emerald-800">
          +{action.points_low} to +{action.points_high} pts
        </span>
      </div>
      <p className="mt-2 text-sm text-slate-600">{action.why}</p>
      <dl className="mt-3 flex flex-wrap gap-x-6 gap-y-1 text-sm">
        <div>
          <dt className="inline text-slate-500">Timeframe: </dt>
          <dd className="inline">{action.timeframe}</dd>
        </div>
        <div>
          <dt className="inline text-slate-500">Effort: </dt>
          <dd className="inline">{action.effort}</dd>
        </div>
        {action.amount_paise != null && (
          <div>
            <dt className="inline text-slate-500">Amount: </dt>
            <dd className="inline">{formatInr(action.amount_paise)}</dd>
          </div>
        )}
        {!action.in_projection && <dd className="text-slate-500">Stretch goal, not in projection</dd>}
      </dl>
      <ol className="mt-3 list-decimal space-y-1 pl-5 text-sm">
        {action.steps.map((step) => (
          <li key={step}>{step}</li>
        ))}
      </ol>
    </li>
  )
}

export function ActionPlanPage() {
  const { personaId } = usePersona()
  const { data, isPending, error, refetch } = useActionPlan(personaId)

  return (
    <div className="max-w-4xl space-y-6">
      <h1 className="text-2xl font-semibold">Your action plan</h1>
      <EstimateNotice>Point impacts are simulated estimates, shown as ranges.</EstimateNotice>
      <QueryStatus isPending={isPending} error={error} onRetry={() => void refetch()} />
      {data && (
        <>
          <section className="rounded-lg border border-slate-200 bg-white p-5">
            <p className="text-sm text-slate-500">If you follow the plan</p>
            <p className="mt-1 text-3xl font-semibold">
              {data.current.score} → {data.projected.score}
              <span className="ml-2 text-base font-normal text-slate-500">
                in about {data.projected_months} months ({data.projected.band})
              </span>
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Actions are simulated together, so the total is less than the sum of each action.
            </p>
          </section>
          {data.actions.length === 0 ? (
            <p className="text-sm text-slate-600">Your profile is in great shape: keep doing what you're doing.</p>
          ) : (
            <ol className="space-y-4">
              {data.actions.map((a, i) => (
                <ActionCard key={a.id} action={a} rank={i + 1} />
              ))}
            </ol>
          )}
        </>
      )}
    </div>
  )
}
