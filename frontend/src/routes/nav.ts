export interface NavItem {
  path: string
  label: string
  milestone: string
}

export const NAV_ITEMS: readonly NavItem[] = [
  { path: '/', label: 'Dashboard', milestone: 'M2' },
  { path: '/action-plan', label: 'Action plan', milestone: 'M4' },
  { path: '/simulator', label: 'What-if simulator', milestone: 'M3' },
  { path: '/loan-savings', label: 'Loan savings', milestone: 'M5' },
  { path: '/coach', label: 'AI coach', milestone: 'M7' },
  { path: '/reminders', label: 'Reminders', milestone: 'M6' },
]
