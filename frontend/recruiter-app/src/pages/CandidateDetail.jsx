import { useParams } from "react-router-dom"
import { useEffect, useState } from "react"
import AdminLayout from "../layout/AdminLayout"
import { getCandidate } from "../api/admin"


export default function CandidateDetail() {
  const { id } = useParams()
  const [candidate, setCandidate] = useState(null)
  const [loading, setLoading] = useState(true)

  function handleDownload() {
    window.open(
      `http://127.0.0.1:8000/download/${id}`,
      "_blank"
    )
  }

  useEffect(() => {
    getCandidate(id)
      .then(data => {
        setCandidate(data)
        setLoading(false)
      })
      .catch(err => {
        console.error("Failed to load candidate:", err)
        setLoading(false)
      })
  }, [id])

  if (loading) {
    return (
      <AdminLayout>
        <div>Loading candidate...</div>
      </AdminLayout>
    )
  }

  if (!candidate) {
    return (
      <AdminLayout>
        <div>Candidate not found.</div>
      </AdminLayout>
    )
  }

  return (
    <AdminLayout>
      <div className="space-y-10 max-w-6xl">

        {/* Header + Download */}
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-3xl font-semibold">
              {candidate.name || "Candidate"}
            </h1>
            <p className="text-muted-foreground">
              {candidate.email || ""}
            </p>
          </div>

          <button
            onClick={handleDownload}
            className="text-blue-600 underline font-medium"
          >
            Download Resume
          </button>
        </div>
        {/* Summary */}
        <div className="border rounded-lg p-4 bg-muted/30">
          <h2 className="font-medium mb-2">Candidate Summary</h2>
          <p className="text-sm leading-relaxed">
            {candidate.summary || "No summary available."}
          </p>
        </div>
        {/* Profile Details */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

          {/* Contact */}
          <div className="border rounded-lg p-4">
            <h3 className="font-medium mb-2">Contact</h3>
            <div className="text-sm space-y-1">
              <div><strong>Email:</strong> {candidate.email || "—"}</div>
              <div><strong>Phone:</strong> {candidate.phone || "—"}</div>
            </div>
          </div>

          {/* Skills */}
          <div className="border rounded-lg p-4">
            <h3 className="font-medium mb-2">Skills</h3>
            <div className="text-sm">
              {candidate.skills?.length
                ? candidate.skills.join(", ")
                : "—"}
            </div>
          </div>

        </div>

        {/* Work Experience */}
        <div className="border rounded-lg p-4">
          <h3 className="font-medium mb-4">Work Experience</h3>

          {candidate.work_experience?.length ? (
            <div className="space-y-4">
              {candidate.work_experience.map((job, idx) => (
                <div key={idx} className="border rounded-md p-3 bg-muted/20">
                  <div className="font-medium">
                    {job.role || "Role"} @ {job.company || "Company"}
                  </div>
                  <div className="text-sm text-muted-foreground">
                    {job.start_date || ""} {job.end_date ? `– ${job.end_date}` : ""}
                  </div>
                  {job.description && (
                    <div className="text-sm mt-2">
                      {job.description}
                    </div>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <div className="text-sm text-muted-foreground">No experience listed.</div>
          )}
        </div>

      </div>
    </AdminLayout>
  )
}