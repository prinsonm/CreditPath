import { Link } from 'react-router'

export function NotFoundPage() {
  return (
    <div className="max-w-3xl">
      <h1 className="text-2xl font-semibold">Page not found</h1>
      <Link to="/" className="mt-2 inline-block text-indigo-700 underline">
        Back to the dashboard
      </Link>
    </div>
  )
}
