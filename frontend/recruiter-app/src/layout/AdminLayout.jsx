import { Link, useLocation } from "react-router-dom"

export default function AdminLayout({ children }) {
  const location = useLocation()

  const navItem = (to, label) => {
    const active = location.pathname === to
    return (
      <Link
        to={to}
        className={`rounded-md px-3 py-2 text-sm font-medium transition
          ${active ? "bg-gray-900 text-white" : "text-gray-700 hover:bg-gray-200"}
        `}
      >
        {label}
      </Link>
    )
  }

  return (
    <div className="flex min-h-screen bg-gray-100">
      {/* Sidebar */}
      <aside className="w-64 border-r bg-white p-4 flex flex-col">
        {/* Brand */}
        <div className="mb-6">
          <div className="text-xl font-semibold tracking-tight">Recruiter</div>
          <div className="text-sm text-gray-500">EnderIT</div>
        </div>

        {/* Navigation */}
        <nav className="flex flex-col space-y-1">
          {navItem("/", "Dashboard")}
          {navItem("/candidates", "Candidates")}
          {navItem("/jobs", "Jobs")}
        </nav>

        {/* Footer */}
        <div className="mt-auto pt-6 text-xs text-gray-400">
          Internal Tool
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-6 overflow-y-auto">
        {children}
      </main>
    </div>
  )
}