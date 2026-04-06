import { useEffect, useState } from "react"
import AdminLayout from "../layout/AdminLayout"
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card"
import { getDashboardStats } from "../api/admin"

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getDashboardStats()
      .then(data => {
        setStats(data)
        setLoading(false)
      })
      .catch(err => {
        console.error("Failed to load dashboard stats", err)
        setLoading(false)
      })
  }, [])

  return (
    <AdminLayout>
      <div className="space-y-6">
        {/* Page Title */}
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Dashboard</h1>
          <p className="text-sm text-muted-foreground">
            Recruiter overview and system status
          </p>
        </div>

        {/* Stat Cards */}
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium">
                Total Candidates
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {loading ? "—" : stats?.total_candidates}
              </div>
              <p className="text-xs text-muted-foreground">
                Candidates in the system
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium">
                Resumes Uploaded
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {loading ? "—" : stats?.resumes_uploaded}
              </div>
              <p className="text-xs text-muted-foreground">
                Parsed successfully
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium">
                Open Jobs
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {loading ? "—" : stats?.active_jobs}
              </div>
              <p className="text-xs text-muted-foreground">
                Active listings
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium">
                New This Week
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {loading ? "—" : stats?.total_candidates}
              </div>
              <p className="text-xs text-muted-foreground">
                Recent candidates
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Placeholder Section */}
        <Card>
          <CardHeader>
            <CardTitle>Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-40 flex items-center justify-center text-sm text-muted-foreground">
              Activity charts and analytics will go here
            </div>
          </CardContent>
        </Card>
      </div>
    </AdminLayout>
  )
}