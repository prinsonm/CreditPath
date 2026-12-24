import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { vi } from 'vitest'
import { App } from './App'
import type { HealthResponse } from './api/health'

const healthy: HealthResponse = {
  status: 'ok',
  version: '0.1.0',
  dependencies: {
    database: { ok: true, detail: 'connected' },
    broker: { ok: true, detail: 'connected' },
    worker: { ok: true, detail: '1 consumer(s)' },
  },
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

function stubFetch(response: Response | Error) {
  const fetchMock = vi.fn(() =>
    response instanceof Error ? Promise.reject(response) : Promise.resolve(response),
  )
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

test('sidebar lists every section', () => {
  stubFetch(Response.json(healthy))
  renderApp()

  const nav = screen.getByRole('navigation', { name: 'Main' })
  for (const label of ['Dashboard', 'Action plan', 'What-if simulator', 'Loan savings', 'AI coach', 'Reminders']) {
    expect(within(nav).getByRole('link', { name: label })).toBeInTheDocument()
  }
})

test('shows healthy status from /api/v1/health', async () => {
  const fetchMock = stubFetch(Response.json(healthy))
  renderApp()

  expect(await screen.findByText('API healthy')).toBeInTheDocument()
  expect(screen.getByText('PostgreSQL')).toBeInTheDocument()
  expect(fetchMock).toHaveBeenCalledWith('/api/v1/health', expect.anything())
})

test('shows unreachable status when the API is down', async () => {
  stubFetch(new TypeError('Failed to fetch'))
  renderApp()

  expect(await screen.findByText('API unreachable')).toBeInTheDocument()
  expect(screen.getByRole('button', { name: 'Try again' })).toBeInTheDocument()
})

test('unbuilt sections show their milestone', () => {
  stubFetch(Response.json(healthy))
  renderApp('/coach')

  expect(screen.getByRole('heading', { name: 'AI coach' })).toBeInTheDocument()
  expect(screen.getByText('Coming in milestone M7.')).toBeInTheDocument()
})
