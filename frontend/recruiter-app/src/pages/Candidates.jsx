import { useEffect, useState } from "react"
import AdminLayout from "../layout/AdminLayout"
import { getCandidates, deleteCandidate } from "../api/admin"
import { useNavigate } from "react-router-dom"


export default function Candidates() {
  const [candidates, setCandidates] = useState([])
  const [loading, setLoading] = useState(true)

  const [search, setSearch] = useState("")
  const [filterCompleted, setFilterCompleted] = useState(false)
  const [filterMissing, setFilterMissing] = useState(false)
  const navigate = useNavigate()
  
  const loadCandidates = () => {
    setLoading(true)

    getCandidates({
      q: search || undefined,
      completed: filterCompleted || undefined,
      missing: filterMissing || undefined,
    })
      .then(data => {
        setCandidates(data)
        setLoading(false)
      })
      .catch(err => {
        console.error("Failed to load candidates:", err)
        setLoading(false)
      })
  }

  useEffect(() => {
    loadCandidates()
  }, [filterCompleted, filterMissing])

  return (
    <AdminLayout>
      <div className="space-y-6">
        <div className="space-y-3">
          <div>
            <h1 className="text-2xl font-semibold">Candidates</h1>
            <p className="text-muted-foreground">
              Search resumes using comma-separated terms (AND logic).
            </p>
          </div>

          <div className="flex gap-4 items-center">
            <input
              type="text"
              placeholder="python, sql, backend"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="border rounded px-3 py-2 w-64"
            />

            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={filterCompleted}
                onChange={(e) => {
                  setFilterCompleted(e.target.checked)
                  if (e.target.checked) setFilterMissing(false)
                }}
              />
              Completed
            </label>

            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={filterMissing}
                onChange={(e) => {
                  setFilterMissing(e.target.checked)
                  if (e.target.checked) setFilterCompleted(false)
                }}
              />
              Incomplete
            </label>

            <button
              className="text-sm underline"
              onClick={loadCandidates}
            >
              Apply
            </button>

            <button
              className="text-sm underline text-muted-foreground"
              onClick={() => {
                setSearch("")
                setFilterCompleted(false)
                setFilterMissing(false)
                loadCandidates()
              }}
            >
              Clear
            </button>
          </div>
        </div>

        <div className="border rounded overflow-hidden">
          <table className="w-full border-collapse">
            <thead className="bg-gray-50">
              <tr>
                <th className="text-left p-3 border-b">Name</th>
                <th className="text-left p-3 border-b">Email</th>
                <th className="text-left p-3 border-b">Phone</th>
                <th className="text-left p-3 border-b">Resume</th>
                <th className="text-left p-3 border-b">Created</th>
                <th className="text-left p-3 border-b">Summary</th>
                <th className="text-left p-3 border-b">Status</th>
                <th className="text-left p-3 border-b">Actions</th>
              </tr>
            </thead>

            <tbody>
              {loading && (
                <tr>
                  <td colSpan={8} className="p-4 text-center">
                    Loading candidates...
                  </td>
                </tr>
              )}

              {!loading && candidates.length === 0 && (
                <tr>
                  <td colSpan={8} className="p-4 text-center">
                    No candidates found.
                  </td>
                </tr>
              )}

              {!loading &&
                candidates.map(candidate => (
                  <tr
                    key={candidate.id}
                    className="hover:bg-gray-50 cursor-pointer"
                    onClick={() => navigate(`/candidates/${candidate.id}`)}
                  >
                    <td className="p-3 border-b">
                      {candidate.name || "Unknown"}
                    </td>
                    <td className="p-3 border-b">
                      {candidate.email || "—"}
                    </td>
                    <td className="p-3 border-b">
                      {candidate.phone || "—"}
                    </td>
                    <td
                      className="p-3 border-b text-blue-600 underline cursor-pointer"
                      onClick={(e) => {
                        e.stopPropagation()
                        navigate(`/candidates/${candidate.id}`)
                      }}
                    >
                      View
                    </td>
                    <td className="p-3 border-b">
                      {candidate.created_at
                        ? new Date(candidate.created_at).toLocaleDateString()
                        : "—"}
                    </td>
                    <td className="p-3 border-b">
                      {candidate.summary || "—"}
                    </td>
                    <td className="p-3 border-b">
                      {candidate.missing_fields &&
                      candidate.missing_fields.length > 0
                        ? "Missing Info"
                        : "Complete"}
                    </td>
                    <td
                      className="p-3 border-b space-x-3"
                      onClick={(e) => e.stopPropagation()}
                    >
                      <button
                        className="text-sm text-red-600 underline"
                        onClick={async () => {
                          if (!confirm("Delete this candidate?")) return

                          try {
                            await deleteCandidate(candidate.id)
                            loadCandidates()
                          } catch (err) {
                            alert("Failed to delete candidate")
                            console.error(err)
                          }
                        }}
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </div>
    </AdminLayout>
  )
}
