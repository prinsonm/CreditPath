import { useQuery } from '@tanstack/react-query'
import { apiGet } from './client'
import type { components } from './schema'

export type HealthResponse = components['schemas']['HealthResponse']

export function useHealth() {
  return useQuery({
    queryKey: ['health'],
    queryFn: ({ signal }) => apiGet<HealthResponse>('/health', { signal }),
    refetchInterval: 15_000,
  })
}
