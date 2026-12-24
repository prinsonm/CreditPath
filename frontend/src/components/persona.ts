import { createContext, useContext } from 'react'

export interface PersonaState {
  personaId: string
  setPersonaId: (id: string) => void
}

export const PersonaContext = createContext<PersonaState | null>(null)

export const DEFAULT_PERSONA = 'rahul'

export function usePersona(): PersonaState {
  const state = useContext(PersonaContext)
  if (!state) throw new Error('usePersona must be used inside the Layout')
  return state
}
