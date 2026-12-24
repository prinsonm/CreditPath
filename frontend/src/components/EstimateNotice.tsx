export function EstimateNotice({ children }: { children?: React.ReactNode }) {
  return (
    <p
      role="note"
      className="rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-900"
    >
      <strong>Estimate, not your real CIBIL score.</strong> CreditPath uses its own explainable
      model on mock data. {children}
    </p>
  )
}
