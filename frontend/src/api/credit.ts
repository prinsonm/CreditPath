import { useMutation, useQuery } from '@tanstack/react-query'
import { apiGet, apiPost } from './client'
import type { components } from './schema'

type Schemas = components['schemas']
export type Persona = Schemas['Persona']
export type ScoreResult = Schemas['ScoreResult']
export type FactorResult = Schemas['FactorResult']
export type ActionPlan = Schemas['ActionPlan']
export type Action = Schemas['Action']
export type Profile = Schemas['ProfileOut']
export type SimulationRequest = Schemas['SimulationRequest']
export type SimulationResult = Schemas['SimulationResult']
export type LoanSavingsRequest = Schemas['LoanSavingsRequest']
export type LoanComparison = Schemas['LoanComparison']
export type AccountKind = Schemas['AccountKind']

export function usePersonas() {
  return useQuery({ queryKey: ['personas'], queryFn: () => apiGet<Persona[]>('/personas') })
}

export function useScore(personaId: string) {
  return useQuery({
    queryKey: ['score', personaId],
    queryFn: () => apiGet<ScoreResult>(`/personas/${personaId}/score`),
  })
}

export function useProfile(personaId: string) {
  return useQuery({
    queryKey: ['profile', personaId],
    queryFn: () => apiGet<Profile>(`/personas/${personaId}/profile`),
  })
}

export function useActionPlan(personaId: string) {
  return useQuery({
    queryKey: ['action-plan', personaId],
    queryFn: () => apiGet<ActionPlan>(`/personas/${personaId}/action-plan`),
  })
}

export function useSimulation(personaId: string) {
  return useMutation({
    mutationFn: (request: SimulationRequest) =>
      apiPost<SimulationResult>(`/personas/${personaId}/simulations`, request),
  })
}

export function useLoanSavings(personaId: string) {
  return useMutation({
    mutationFn: (request: LoanSavingsRequest) =>
      apiPost<LoanComparison>(`/personas/${personaId}/loan-savings`, request),
  })
}
