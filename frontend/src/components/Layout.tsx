import { useState } from 'react'
import { NavLink, Outlet } from 'react-router'
import { NAV_ITEMS } from '../routes/nav'
import { ApiStatus } from './ApiStatus'

export function Layout() {
  const [menuOpen, setMenuOpen] = useState(false)

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 md:flex">
      <header className="flex items-center justify-between border-b border-slate-200 bg-white px-4 py-3 md:hidden">
        <span className="text-lg font-semibold">CreditPath</span>
        <button
          type="button"
          className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
          aria-expanded={menuOpen}
          aria-controls="sidebar"
          onClick={() => setMenuOpen((open) => !open)}
        >
          {menuOpen ? 'Close menu' : 'Menu'}
        </button>
      </header>

      <aside
        id="sidebar"
        className={`${menuOpen ? 'block' : 'hidden'} border-b border-slate-200 bg-white md:flex md:w-64 md:shrink-0 md:flex-col md:border-r md:border-b-0`}
      >
        <div className="hidden px-6 py-5 md:block">
          <span className="text-xl font-semibold">CreditPath</span>
          <p className="text-xs text-slate-500">Understand and improve your credit score</p>
        </div>
        <nav aria-label="Main" className="px-3 py-2 md:flex-1">
          <ul className="space-y-1">
            {NAV_ITEMS.map((item) => (
              <li key={item.path}>
                <NavLink
                  to={item.path}
                  end={item.path === '/'}
                  onClick={() => setMenuOpen(false)}
                  className={({ isActive }) =>
                    `block rounded-md px-3 py-2 text-sm font-medium ${
                      isActive
                        ? 'bg-indigo-50 text-indigo-700'
                        : 'text-slate-700 hover:bg-slate-100'
                    }`
                  }
                >
                  {item.label}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
        <div className="border-t border-slate-200 px-6 py-4">
          <ApiStatus />
        </div>
      </aside>

      <main className="flex-1 px-4 py-6 md:px-10 md:py-8">
        <Outlet />
      </main>
    </div>
  )
}
