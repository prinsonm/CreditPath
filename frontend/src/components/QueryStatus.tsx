interface Props {
  isPending: boolean
  error: Error | null
  onRetry?: () => void
}

/** Loading and error states shared by every data view. Renders nothing once data is ready. */
export function QueryStatus({ isPending, error, onRetry }: Props) {
  if (error) {
    return (
      <div role="alert" className="rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-800">
        <p>Something went wrong: {error.message}</p>
        {onRetry && (
          <button type="button" onClick={onRetry} className="mt-2 rounded-md border border-red-300 px-3 py-1">
            Try again
          </button>
        )}
      </div>
    )
  }
  if (isPending) return <p className="text-sm text-slate-600">Loading…</p>
  return null
}
