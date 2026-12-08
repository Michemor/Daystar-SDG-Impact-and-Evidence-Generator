import { Link, useLocation, useNavigate } from 'react-router-dom'
import { 
  FileText,
  Menu
} from 'lucide-react'
import useSignedIn from './useSignedIn'
import daystarLogo from "../assets/daystarLogo.png";

export default function TopNavigation({ sidebarOpen, onToggleSidebar, desktopExpanded, onToggleDesktop }) {
  const navigate = useNavigate()
  const location = useLocation()
  const signedIn = useSignedIn()

  return (
    <header className="bg-white border-b-2 border-gray-200 shadow-sm sticky top-0 z-50 backdrop-blur-md">
      <div className="flex items-center justify-between gap-x-3 gap-y-1 flex-wrap px-3 py-2 sm:px-4 lg:h-16 lg:flex-nowrap lg:py-0">
        {/* Left Section - Menu Toggle & Logo & Title */}
        <div className="flex min-w-0 items-center gap-2 sm:gap-3">
          {/* Sidebar Toggle Button */}
          <button
            onClick={onToggleSidebar}
            type="button"
            className="shrink-0 rounded-lg p-2 text-gray-600 hover:bg-gray-100 lg:hidden"
            aria-label="Toggle sidebar"
            aria-controls="dashboard-navigation"
            aria-expanded={sidebarOpen}
          >
            <Menu className="w-6 h-6" />
          </button>

          <button type="button" onClick={onToggleDesktop} aria-label="Toggle desktop sidebar"
            aria-controls="dashboard-navigation" aria-expanded={desktopExpanded ?? undefined}
            className="hidden shrink-0 rounded-lg p-2 text-gray-600 hover:bg-gray-100 lg:block">
            <Menu className="w-6 h-6" />
          </button>

          <img
            src={daystarLogo}
            alt="Daystar University Logo"
            className="h-8 w-auto shrink-0 object-contain sm:h-10"
          />
          <div className="hidden leading-tight sm:block">
            <h1 className="text-lg font-semibold text-gray-800">Daystar University</h1>
            <p className="text-sm text-gray-500">SDG Impact Dashboard</p>
          </div>
          <div className="sm:hidden">
            <h1 className="text-sm font-semibold text-gray-800">SDG Dashboard</h1>
          </div>
        </div>

        {/* Right Section */}
        <div className="flex flex-wrap items-center gap-2">
          {!signedIn && (
            <div className="flex flex-wrap items-center gap-2 text-sm font-medium text-blue-700">
              <Link className="whitespace-nowrap py-1" to="/login" state={{ from: location }}>Sign in</Link>
              <Link className="whitespace-nowrap py-1" to="/signup" state={{ from: location }}>Create account</Link>
            </div>
          )}
          <button
            onClick={() => navigate('/reports')}
            className="hidden shrink-0 items-center gap-2 whitespace-nowrap lg:flex px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 focus:ring-4 focus:ring-blue-200 transition-all duration-200 font-medium text-sm"
          >
            <FileText className="w-4 h-4" />
            <span>Generate Report</span>
          </button>
        </div>
      </div>
    </header>
  )
}
