import { useEffect, useState, type FormEvent } from 'react'
import { useLoanSavings, type LoanSavingsRequest } from '../api/credit'
import { EstimateNotice } from '../components/EstimateNotice'
import { usePersona } from '../components/persona'
import { QueryStatus } from '../components/QueryStatus'
import { formatInr } from '../lib/format'

type LoanType = LoanSavingsRequest['loan_type']

const LOAN_TYPES: { value: LoanType; label: string; amount: number; months: number }[] = [
  { value: 'personal_loan', label: 'Personal loan', amount: 500000, months: 36 },
  { value: 'auto_loan', label: 'Car loan', amount: 800000, months: 60 },
  { value: 'home_loan', label: 'Home loan', amount: 5000000, months: 240 },
]

const inputClass = 'mt-1 w-full rounded-md border border-slate-300 bg-white px-2 py-1.5 text-sm'

export function LoanSavingsPage() {
  const { personaId } = usePersona()
  const savings = useLoanSavings(personaId)
  const { mutate } = savings
  const [loanType, setLoanType] = useState<LoanType>('personal_loan')
  const [amount, setAmount] = useState('500000')
  const [months, setMonths] = useState('36')

  function request(): LoanSavingsRequest | null {
    const rupees = Number(amount)
    const tenure = Number(months)
    if (!(rupees > 0) || !(tenure >= 6 && tenure <= 360)) return null
    return { loan_type: loanType, principal_paise: Math.round(rupees * 100), tenure_months: tenure }
  }

  // Recalculate with the current inputs whenever the persona changes.
  useEffect(() => {
    mutate({ loan_type: 'personal_loan', principal_paise: 50_000_000, tenure_months: 36 })
    setLoanType('personal_loan')
    setAmount('500000')
    setMonths('36')
  }, [personaId, mutate])

  function onSubmit(event: FormEvent) {
    event.preventDefault()
    const body = request()
    if (body) mutate(body)
  }

  const r = savings.data

  return (
    <div className="max-w-4xl space-y-6">
      <h1 className="text-2xl font-semibold">Loan savings</h1>
      <EstimateNotice>
        Interest rates are <strong>indicative</strong> examples by score tier, not offers from any lender.
      </EstimateNotice>

      <form onSubmit={onSubmit} className="grid gap-4 rounded-lg border border-slate-200 bg-white p-5 sm:grid-cols-4 sm:items-end">
        <div>
          <label htmlFor="loan-type" className="text-sm font-medium">
            Loan type
          </label>
          <select
            id="loan-type"
            value={loanType}
            onChange={(e) => {
              const next = LOAN_TYPES.find((t) => t.value === e.target.value)
              if (!next) return
              setLoanType(next.value)
              setAmount(String(next.amount))
              setMonths(String(next.months))
            }}
            className={inputClass}
          >
            {LOAN_TYPES.map((t) => (
              <option key={t.value} value={t.value}>
                {t.label}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label htmlFor="loan-amount" className="text-sm font-medium">
            Amount (₹)
          </label>
          <input id="loan-amount" type="number" min={1} step={10000} value={amount} onChange={(e) => setAmount(e.target.value)} className={inputClass} />
        </div>
        <div>
          <label htmlFor="tenure" className="text-sm font-medium">
            Tenure (months)
          </label>
          <input id="tenure" type="number" min={6} max={360} value={months} onChange={(e) => setMonths(e.target.value)} className={inputClass} />
        </div>
        <button type="submit" className="rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white">
          Compare
        </button>
      </form>

      <QueryStatus isPending={savings.isPending} error={savings.error} />

      {r && (
        <section aria-live="polite" className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            {[
              { title: 'At your score today', q: r.current },
              { title: 'After your action plan', q: r.projected },
            ].map(({ title, q }) => (
              <div key={title} className="rounded-lg border border-slate-200 bg-white p-5">
                <h2 className="text-sm text-slate-500">
                  {title} (estimated {q.score})
                </h2>
                <dl className="mt-2 space-y-1 text-sm">
                  <div className="flex justify-between">
                    <dt>Indicative rate</dt>
                    <dd className="font-medium">{Number(q.annual_rate_percent).toFixed(2)}% p.a.</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt>Monthly EMI</dt>
                    <dd className="font-medium">{formatInr(q.emi_paise)}</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt>Total interest</dt>
                    <dd className="font-medium">{formatInr(q.total_interest_paise)}</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt>Total repaid</dt>
                    <dd>{formatInr(q.total_paid_paise)}</dd>
                  </div>
                </dl>
              </div>
            ))}
          </div>
          <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-5">
            {r.interest_saved_paise > 0 ? (
              <p className="text-emerald-900">
                Improving your score first could save about{' '}
                <strong className="text-xl">{formatInr(r.interest_saved_paise)}</strong> in interest (
                {formatInr(r.emi_saved_paise)} less every month).
              </p>
            ) : (
              <p className="text-slate-700">
                Your projected score stays in the same rate tier, so waiting would not lower this loan's
                indicative rate.
              </p>
            )}
          </div>
        </section>
      )}
    </div>
  )
}
