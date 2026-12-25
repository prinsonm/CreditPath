import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { vi } from 'vitest'
import { App } from './App'
import type { ActionPlan, Persona, ScoreResult } from './api/credit'
import type { HealthResponse } from './api/health'

const healthy: HealthResponse = {
  status: 'ok',
  mode: 'full',
  version: '0.1.0',
  dependencies: { database: { ok: true, detail: 'connected' } },
}

const personas: Persona[] = [
  { id: 'rahul', name: 'Rahul', age: 31, city: 'Pune', tagline: 'Cards nearly maxed out' },
]

const factor = {
  key: 'utilisation',
  label: 'Credit utilisation',
  weight: 0.3,
  value: 0.15,
  points: 26,
  max_points: 180,
  rating: 'Poor',
  summary: "You're using 80% of your ₹2,50,000 total card limit.",
  tip: 'Under 30% on every card is good.',
}

const score: ScoreResult = {
  score: 696,
  band: 'Fair',
  factors: [factor],
  model_version: '0.1.0',
  is_estimate: true,
}

const plan: ActionPlan = {
  current: score,
  projected: { ...score, score: 832, band: 'Excellent' },
  projected_months: 12,
  actions: [
    {
      id: 'paydown_30',
      title: 'Pay ₹1,25,000 to bring each card under 30% usage',
      why: 'Fastest factor to fix.',
      steps: ['Pay ₹83,000 on your HDFC Bank credit card (now 85% used).'],
      timeframe: '30–45 days',
      effort: 'Medium',
      points: 118,
      points_low: 88,
      points_high: 148,
      amount_paise: 12_500_000,
      months_ahead: 0,
      in_projection: true,
    },
  ],
}

const ROUTES: Record<string, unknown> = {
  '/api/v1/health': healthy,
  '/api/v1/personas': personas,
  '/api/v1/personas/rahul/score': score,
  '/api/v1/personas/rahul/action-plan': plan,
}

function stubApi(down = false) {
  vi.stubGlobal(
    'fetch',
    vi.fn((url: string) => {
      if (down) return Promise.reject(new TypeError('Failed to fetch'))
      const body = ROUTES[url]
      return Promise.resolve(body ? Response.json(body) : new Response('{}', { status: 404 }))
    }),
  )
}

function renderApp(path = '/') {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}>
        <App />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

test('sidebar shows only built sections', () => {
  stubApi()
  renderApp()

  const nav = screen.getByRole('navigation', { name: 'Main' })
  const links = within(nav).getAllByRole('link').map((l) => l.textContent)
  expect(links).toEqual(['Dashboard', 'Action plan', 'What-if simulator', 'Loan savings', 'Credit coach'])
})

test('dashboard shows the estimated score, factors and disclaimer', async () => {
  stubApi()
  renderApp()

  expect(await screen.findByRole('img', { name: /Estimated score: 696 of 900, Fair/ })).toBeInTheDocument()
  expect(screen.getByText('Credit utilisation')).toBeInTheDocument()
  expect(screen.getByText(/Estimate, not your real CIBIL score/)).toBeInTheDocument()
  expect(await screen.findByText('API healthy')).toBeInTheDocument()
})

test('action plan shows ranked actions with exact rupee amounts and a range', async () => {
  stubApi()
  renderApp('/action-plan')

  expect(await screen.findByText('Pay ₹1,25,000 to bring each card under 30% usage')).toBeInTheDocument()
  expect(screen.getByText('+88 to +148 pts')).toBeInTheDocument()
  expect(screen.getByText(/696 → 832/)).toBeInTheDocument()
})

test('demo mode reads as healthy, not degraded', async () => {
  ROUTES['/api/v1/health'] = { status: 'ok', mode: 'demo', version: '0.1.0', dependencies: {} }
  try {
    stubApi()
    renderApp()
    expect(await screen.findByText('API healthy (demo mode)')).toBeInTheDocument()
  } finally {
    ROUTES['/api/v1/health'] = healthy
  }
})

test('shows an error state when the API is down', async () => {
  stubApi(true)
  renderApp()

  expect(await screen.findByText('API unreachable')).toBeInTheDocument()
  expect(await screen.findByRole('button', { name: 'Try again' })).toBeInTheDocument()
})
