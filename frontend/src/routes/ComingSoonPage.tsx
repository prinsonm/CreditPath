interface Props {
  title: string
  milestone: string
}

export function ComingSoonPage({ title, milestone }: Props) {
  return (
    <div className="max-w-3xl">
      <h1 className="text-2xl font-semibold">{title}</h1>
      <p className="mt-2 text-slate-600">Coming in milestone {milestone}.</p>
    </div>
  )
}
