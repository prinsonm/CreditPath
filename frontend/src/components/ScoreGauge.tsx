const MIN = 300
const MAX = 900

interface Props {
  score: number
  band: string
  label?: string
}

/** Semicircle gauge from 300 to 900. The number and band are text, not just colour. */
export function ScoreGauge({ score, band, label = 'Estimated score' }: Props) {
  const fraction = Math.min(1, Math.max(0, (score - MIN) / (MAX - MIN)))
  const radius = 80
  const circumference = Math.PI * radius
  const colour =
    score >= 750 ? '#059669' : score >= 700 ? '#16a34a' : score >= 650 ? '#d97706' : '#dc2626'

  return (
    <figure className="flex flex-col items-center">
      <svg viewBox="0 0 200 115" className="w-56" role="img" aria-label={`${label}: ${score} of 900, ${band}`}>
        <path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="#e2e8f0" strokeWidth="16" strokeLinecap="round" />
        <path
          d="M 20 100 A 80 80 0 0 1 180 100"
          fill="none"
          stroke={colour}
          strokeWidth="16"
          strokeLinecap="round"
          strokeDasharray={`${fraction * circumference} ${circumference}`}
        />
        <text x="100" y="88" textAnchor="middle" className="fill-slate-900 text-4xl font-semibold">
          {score}
        </text>
        <text x="100" y="108" textAnchor="middle" className="fill-slate-500 text-[10px]">
          300 – 900
        </text>
      </svg>
      <figcaption className="text-center">
        <span className="block text-sm text-slate-500">{label}</span>
        <span className="text-lg font-medium">{band}</span>
      </figcaption>
    </figure>
  )
}
