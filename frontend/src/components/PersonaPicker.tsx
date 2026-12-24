import { usePersonas } from '../api/credit'
import { usePersona } from './persona'

export function PersonaPicker() {
  const { personaId, setPersonaId } = usePersona()
  const { data, isError } = usePersonas()

  return (
    <div className="px-6 pb-3">
      <label htmlFor="persona" className="block text-xs font-medium text-slate-500">
        Demo persona (fictional)
      </label>
      <select
        id="persona"
        value={personaId}
        onChange={(event) => setPersonaId(event.target.value)}
        className="mt-1 w-full rounded-md border border-slate-300 bg-white px-2 py-1.5 text-sm"
      >
        {(data ?? []).map((p) => (
          <option key={p.id} value={p.id}>
            {p.name}, {p.age}, {p.city}
          </option>
        ))}
      </select>
      {isError && <p className="mt-1 text-xs text-red-700">Could not load personas.</p>}
      {data && (
        <p className="mt-1 text-xs text-slate-500">
          {data.find((p) => p.id === personaId)?.tagline}
        </p>
      )}
    </div>
  )
}
