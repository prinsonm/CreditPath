import { useState, type FormEvent } from 'react'
import { useProfile, useSimulation, type AccountKind, type SimulationRequest } from '../api/credit'
import { EstimateNotice } from '../components/EstimateNotice'
import { usePersona } from '../components/persona'
import { QueryStatus } from '../components/QueryStatus'
import { formatDelta, formatInr, formatPercent } from '../lib/format'

type Scenario = 'pay_down_card' | 'new_enquiry' | 'miss_payment'

const SCENARIOS: { value: Scenario; label: string }[] = [
  { value: 'pay_down_card', label: 'Pay down a card' },
  { value: 'new_enquiry', label: 'Apply for new credit' },
  { value: 'miss_payment', label: 'Miss a payment' },
]

const PRODUCTS: { value: AccountKind; label: string }[] = [
  { value: 'personal_loan', label: 'Personal loan' },
  { value: 'credit_card', label: 'Credit card' },
  { value: 'home_loan', label: 'Home loan' },
  { value: 'auto_loan', label: 'Car loan' },
]

const inputClass = 'mt-1 w-full rounded-md border border-slate-300 bg-white px-2 py-1.5 text-sm'

export function SimulatorPage() {
  const { personaId } = usePersona()
  // Remount the form when the persona changes so stale account ids are never submitted.
  return <Simulator key={personaId} personaId={personaId} />
}

function Simulator({ personaId }: { personaId: string }) {
  const profile = useProfile(personaId)
  const simulation = useSimulation(personaId)
  const [scenario, setScenario] = useState<Scenario>('pay_down_card')
  const [accountId, setAccountId] = useState('')
  const [amount, setAmount] = useState('20000')
  const [product, setProduct] = useState<AccountKind>('personal_loan')
  const [daysLate, setDaysLate] = useState('30')

  const accounts = profile.data?.accounts ?? []
  const cards = accounts.filter((a) => a.utilisation != null)
  const choices = scenario === 'pay_down_card' ? cards : accounts
  const selected = choices.find((a) => a.id === accountId) ?? choices[0]

  function buildRequest(): SimulationRequest | null {
    if (scenario === 'new_enquiry') return { months_ahead: 0, changes: [{ type: 'new_enquiry', product }] }
    if (!selected) return null
    if (scenario === 'miss_payment') {
      return {
        months_ahead: 0,
        changes: [{ type: 'miss_payment', account_id: selected.id, days_past_due: Number(daysLate) }],
      }
    }
    const rupees = Number(amount)
    if (!Number.isFinite(rupees) || rupees <= 0) return null
    return {
      months_ahead: 0,
      changes: [{ type: 'pay_down_card', account_id: selected.id, amount_paise: Math.round(rupees * 100) }],
    }
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault()
    const request = buildRequest()
    if (request) simulation.mutate(request)
  }

  const result = simulation.data

  return (
    <div className="max-w-4xl space-y-6">
      <h1 className="text-2xl font-semibold">What-if simulator</h1>
      <EstimateNotice>Results show how our model would react, not a guaranteed change.</EstimateNotice>
      <QueryStatus isPending={profile.isPending} error={profile.error} onRetry={() => void profile.refetch()} />

      {profile.data && (
        <form onSubmit={onSubmit} className="space-y-4 rounded-lg border border-slate-200 bg-white p-5">
          <fieldset>
            <legend className="text-sm font-medium">Scenario</legend>
            <div className="mt-2 flex flex-wrap gap-2">
              {SCENARIOS.map((s) => (
                <label
                  key={s.value}
                  className={`cursor-pointer rounded-md border px-3 py-1.5 text-sm ${
                    scenario === s.value ? 'border-indigo-500 bg-indigo-50 text-indigo-800' : 'border-slate-300'
                  }`}
                >
                  <input
                    type="radio"
                    name="scenario"
                    value={s.value}
                    checked={scenario === s.value}
                    onChange={() => {
                      setScenario(s.value)
                      setAccountId('')
                      simulation.reset()
                    }}
                    className="sr-only"
                  />
                  {s.label}
                </label>
              ))}
            </div>
          </fieldset>

          {scenario !== 'new_enquiry' && (
            <div>
              <label htmlFor="account" className="text-sm font-medium">
                {scenario === 'pay_down_card' ? 'Card' : 'Account'}
              </label>
              <select
                id="account"
                value={selected?.id ?? ''}
                onChange={(e) => setAccountId(e.target.value)}
                className={inputClass}
              >
                {choices.map((a) => (
                  <option key={a.id} value={a.id}>
                    {a.name}: {formatInr(a.balance_paise)} owed
                    {a.utilisation != null ? ` of ${formatInr(a.limit_paise)} (${formatPercent(a.utilisation)} used)` : ''}
                  </option>
                ))}
              </select>
            </div>
          )}

          {scenario === 'pay_down_card' && (
            <div>
              <label htmlFor="amount" className="text-sm font-medium">
                Amount to pay (₹)
              </label>
              <input
                id="amount"
                type="number"
                inputMode="numeric"
                min={1}
                step={500}
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                className={inputClass}
              />
            </div>
          )}

          {scenario === 'new_enquiry' && (
            <div>
              <label htmlFor="product" className="text-sm font-medium">
                What would you apply for?
              </label>
              <select
                id="product"
                value={product}
                onChange={(e) => setProduct(e.target.value as AccountKind)}
                className={inputClass}
              >
                {PRODUCTS.map((p) => (
                  <option key={p.value} value={p.value}>
                    {p.label}
                  </option>
                ))}
              </select>
            </div>
          )}

          {scenario === 'miss_payment' && (
            <div>
              <label htmlFor="days" className="text-sm font-medium">
                Days late
              </label>
              <select id="days" value={daysLate} onChange={(e) => setDaysLate(e.target.value)} className={inputClass}>
                {['15', '30', '60', '90'].map((d) => (
                  <option key={d} value={d}>
                    {d} days
                  </option>
                ))}
              </select>
            </div>
          )}

          <button
            type="submit"
            disabled={simulation.isPending}
            className="rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white disabled:opacity-60"
          >
            {simulation.isPending ? 'Simulating…' : 'Run simulation'}
          </button>
          <QueryStatus isPending={false} error={simulation.error} />
        </form>
      )}

      {result && (
        <section aria-live="polite" className="rounded-lg border border-slate-200 bg-white p-5">
          <p className="text-sm text-slate-500">Estimated score</p>
          <p className="mt-1 text-3xl font-semibold">
            {result.before.score} → {result.after.score}{' '}
            <span className={result.delta > 0 ? 'text-emerald-700' : result.delta < 0 ? 'text-red-700' : 'text-slate-600'}>
              ({formatDelta(result.delta)} points)
            </span>
          </p>
          <table className="mt-4 w-full text-left text-sm">
            <caption className="sr-only">Change by factor</caption>
            <thead className="text-slate-500">
              <tr>
                <th className="py-1 font-normal">Factor</th>
                <th className="py-1 text-right font-normal">Before</th>
                <th className="py-1 text-right font-normal">After</th>
                <th className="py-1 text-right font-normal">Change</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {result.factor_deltas.map((f) => (
                <tr key={f.key}>
                  <td className="py-1.5">{f.label}</td>
                  <td className="py-1.5 text-right">{f.before}</td>
                  <td className="py-1.5 text-right">{f.after}</td>
                  <td className="py-1.5 text-right font-medium">{f.delta === 0 ? '–' : formatDelta(f.delta)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <ul className="mt-4 space-y-1 text-sm text-slate-600">
            {result.after.factors
              .filter((f) => result.factor_deltas.some((d) => d.key === f.key && d.delta !== 0))
              .map((f) => (
                <li key={f.key}>
                  <strong>{f.label}:</strong> {f.summary}
                </li>
              ))}
          </ul>
        </section>
      )}
    </div>
  )
}
