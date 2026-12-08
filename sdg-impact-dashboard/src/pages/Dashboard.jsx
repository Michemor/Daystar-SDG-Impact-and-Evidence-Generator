import { useState } from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import TopNavigation from '../components/TopNavigation'
import SideMenu from '../components/SideMenu'
import FloatingActionButton from '../components/FloatingActionButton'

export default function Dashboard() {
  const [sidebarLocation, setSidebarLocation] = useState(null)
  const [desktopExpanded, setDesktopExpanded] = useState(null)
  const location = useLocation()
  const sidebarOpen = sidebarLocation === location.key
  const showAddEntry = location.pathname.replace(/[/]+$/, '') !== '/add-entry'

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-blue-100 to-blue-200">
      <TopNavigation sidebarOpen={sidebarOpen} desktopExpanded={desktopExpanded}
        onToggleDesktop={() => setDesktopExpanded(expanded => !(expanded ?? window.matchMedia('(min-width: 80rem)').matches))}
        onToggleSidebar={() => setSidebarLocation(sidebarOpen ? null : location.key)} />
      <SideMenu open={sidebarOpen} desktopExpanded={desktopExpanded} onNavigate={() => setSidebarLocation(null)} />
      <main className={`min-w-0 pb-24 pt-2 ${desktopExpanded === true ? 'lg:ml-60' :
        desktopExpanded === false ? 'lg:ml-[72px]' : 'lg:ml-[72px] xl:ml-60'}`}>
        <div className="max-w-7xl mx-auto px-4">
          <Outlet />
        </div>
      </main>
      
      {/* Floating Action Button for adding new entries */}
      {showAddEntry && <FloatingActionButton label="Add New Entry" />}
    </div>
  )
}
