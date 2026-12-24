export interface NavItem {
  path: string
  label: string
}

// Only sections that are built appear here.
export const NAV_ITEMS: readonly NavItem[] = [
  { path: '/', label: 'Dashboard' },
  { path: '/action-plan', label: 'Action plan' },
  { path: '/simulator', label: 'What-if simulator' },
  { path: '/loan-savings', label: 'Loan savings' },
  { path: '/coach', label: 'Credit coach' },
]
