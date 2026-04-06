import { useEffect, useState } from "react"
import { useNavigate } from "react-router-dom"
import AdminLayout from "../layout/AdminLayout"
import { getJobs, deleteJob } from "../api/admin"

export default function Jobs() {
  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  const loadJobs = () => {
    setLoading(true)
    getJobs()
      .then(data => {
        setJobs(data)
        setLoading(false)
      })
      .catch(err => {
        console.error("Failed to load jobs:", err)
        setLoading(false)
      })
  }

  useEffect(() => {
    loadJobs()
  }, [])

  if (loading) {
    return (
      <AdminLayout>
        <p>Loading jobs...</p>
      </AdminLayout>
    )
  }

  return (
    <AdminLayout>
      <div className="space-y-6 max-w-5xl">

        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-semibold">Jobs</h1>

          <button
            className="text-blue-600 underline"
            onClick={() => navigate("/jobs/new")}
          >
            + New Job
          </button>
        </div>

        <div className="border rounded-lg overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b bg-muted/30">
                <th className="text-left p-3">Title</th>
                <th className="text-left p-3">Company</th>
                <th className="text-left p-3">Created</th>
                <th className="text-left p-3">Actions</th>
              </tr>
            </thead>

            <tbody>
              {jobs.map(job => (
                <tr
                  key={job.id}
                  className="border-b hover:bg-muted/20 cursor-pointer"
                  onClick={() => navigate(`/jobs/${job.id}`)}
                >
                  <td className="p-3">{job.title}</td>
                  <td className="p-3">{job.company}</td>
                  <td className="p-3">
                    {job.created_at
                      ? new Date(job.created_at).toLocaleDateString()
                      : "—"}
                  </td>

                  <td
                    className="p-3"
                    onClick={e => e.stopPropagation()}
                  >
                    <button
                      className="text-red-600 underline text-sm"
                      onClick={async () => {
                        if (!confirm("Delete this job?")) return
                        try {
                          await deleteJob(job.id)
                          loadJobs()
                        } catch (err) {
                          console.error(err)
                          alert("Failed to delete job")
                        }
                      }}
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}

              {jobs.length === 0 && (
                <tr>
                  <td
                    colSpan={4}
                    className="p-6 text-center text-muted-foreground"
                  >
                    No jobs found
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

      </div>
    </AdminLayout>
  )
}
