const inr = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  maximumFractionDigits: 0,
})

/** Paise to "₹1,50,000" with Indian digit grouping. */
export function formatInr(paise: number): string {
  return inr.format(Math.round(paise / 100))
}

export function formatDelta(points: number): string {
  return points > 0 ? `+${points}` : `${points}`
}

export function formatPercent(fraction: number): string {
  return `${Math.round(fraction * 100)}%`
}
