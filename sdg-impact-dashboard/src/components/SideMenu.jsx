import { useNavigate, useLocation } from 'react-router-dom'
import {
  LayoutDashboard,
  Briefcase,
  FileText,
  Target,
  LogOut
} from 'lucide-react'

import { clearTokens } from '../services/apiClient'
import useSignedIn from './useSignedIn'

const menuItems = [
  { text: 'Overview', icon: LayoutDashboard, path: '/' },
  { text: 'Projects and Publications', icon: Briefcase, path: '/projects' },
  { text: 'SDG Analysis', icon: Target, path: '/sdg-analysis' },
  { text: 'Reports', icon: FileText, path: '/reports' },
]

export default function SideMenu({ open, desktopExpanded, onNavigate }) {
  const navigate = useNavigate()
  const location = useLocation()
  const signedIn = useSignedIn()

  const desktopWidth = desktopExpanded === true ? 'lg:w-60' :
    desktopExpanded === false ? 'lg:w-[72px]' : 'lg:w-[72px] xl:w-60'
  const labelVisibility = desktopExpanded === true ? '' :
    desktopExpanded === false ? 'lg:hidden' : 'lg:hidden xl:block'

  return (
    <aside
      id="dashboard-navigation"
      className={`${open ? 'flex' : 'hidden'} flex-col border-b border-gray-200 bg-white lg:fixed lg:inset-y-0 lg:left-0 lg:top-16 lg:z-40 lg:flex ${desktopWidth} lg:overflow-y-auto lg:border-b-0 lg:border-r`}
    >
      <nav aria-label="Dashboard" className="flex-1 py-2 lg:py-4">
        <ul className="space-y-1 px-2">
          {menuItems.map((item) => {
            const Icon = item.icon
            const isActive = location.pathname === item.path

            return (
              <li key={item.path}>
                <button
                  onClick={() => {
                    navigate(item.path)
                    onNavigate()
                  }}
                  className={`w-full flex items-center gap-3 px-3 py-3 rounded-lg transition-all duration-200 group ${isActive
                      ? 'bg-blue-600 text-white'
                      : 'text-gray-700 hover:bg-blue-50 hover:text-blue-600'
                    }`}
                  aria-label={item.text}
                  aria-current={isActive ? 'page' : undefined}
                  title={item.text}
                >
                  <Icon
                    className={`w-5 h-5 flex-shrink-0 ${isActive ? 'text-white' : 'text-blue-600 group-hover:text-blue-600'
                      }`}
                  />
                  <span className={`truncate text-sm font-medium ${labelVisibility}`}>{item.text}</span>
                </button>
              </li>
            )
          })}
        </ul>
      </nav>

      {signedIn && <div className="border-t border-gray-200 p-2">
        <button
          onClick={() => {
            if (window.confirm('Are you sure you want to sign out?')) {
              clearTokens()
              navigate('/')
              onNavigate()
            }
          }}
          aria-label="Sign out"
          title="Sign out"
          className={`w-full flex items-center gap-3 px-3 py-3 rounded-lg transition-all duration-200 group text-red-600 hover:bg-red-50 hover:text-red-700`}
        >
          <LogOut
            className={`w-5 h-5 flex-shrink-0 text-red-600 group-hover:text-red-700`}
          />
          <span className={`truncate text-sm font-medium ${labelVisibility}`}>Sign Out</span>
        </button>
      </div>}
    </aside>
  )
}
