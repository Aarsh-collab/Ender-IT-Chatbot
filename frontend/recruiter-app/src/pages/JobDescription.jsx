import { useEffect, useState } from "react"
import { useParams, useNavigate } from "react-router-dom"
import AdminLayout from "../layout/AdminLayout"
import { getJob, updateJob, deleteJob } from "../api/admin"

export default function JobDescription() {
  const { id } = useParams()
  const navigate = useNavigate()

  const [job, setJob] = useState(null)
  const [form, setForm] = useState({
    title: "",
    company: "",
    description: "",
    salary_min: 0,
    salary_max: 0,
    location: "",
    is_active: true,
  })
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    getJob(id)
      .then(data => {
        setJob(data)
        setForm({
          title: data.title || "",
          company: data.company || "",
          description: data.description || "",
          salary_min: data.salary_min ?? 0,
          salary_max: data.salary_max ?? 0,
          location: data.location || "",
          is_active: data.is_active ?? true,
        })
        setLoading(false)
      })
      .catch(err => {
        console.error(err)
        setError("Failed to load job")
        setLoading(false)
      })
  }, [id])

  function handleChange(e) {
    const { name, value, type, checked } = e.target

    setForm({
      ...form,
      [name]: type === "checkbox"
        ? checked
        : type === "number"
        ? Number(value)
        : value,
    })
  }

  async function handleSave() {
    if (form.salary_min > form.salary_max) {
      setError("Salary min cannot be greater than salary max")
      return
    }

    setSaving(true)
    setError(null)

    try {
      await updateJob(id, form)
      navigate("/jobs")
    } catch (err) {
      console.error(err)
      setError("Failed to save changes")
      setSaving(false)
    }
  }

  async function handleDelete() {
    if (!confirm("Delete this job?")) return

    try {
      await deleteJob(id)
      navigate("/jobs")
    } catch (err) {
      console.error(err)
      alert("Failed to delete job")
    }
  }

  if (loading) {
    return (
      <AdminLayout>
        <p>Loading job...</p>
      </AdminLayout>
    )
  }

  if (!job) {
    return (
      <AdminLayout>
        <p>Job not found</p>
      </AdminLayout>
    )
  }

  return (
    <AdminLayout>
      <div className="max-w-4xl space-y-6">

        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-semibold">Edit Job</h1>

          <button
            className="text-red-600 underline text-sm"
            onClick={handleDelete}
          >
            Delete Job
          </button>
        </div>

        <div className="space-y-4">

          <div>
            <label className="block text-sm font-medium mb-1">
              Job Title
            </label>
            <input
              name="title"
              value={form.title}
              onChange={handleChange}
              className="w-full border rounded px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">
              Company
            </label>
            <input
              name="company"
              value={form.company}
              onChange={handleChange}
              className="w-full border rounded px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">
              Location
            </label>
            <input
              name="location"
              value={form.location}
              onChange={handleChange}
              className="w-full border rounded px-3 py-2"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium mb-1">
                Salary Min
              </label>
              <input
                type="number"
                name="salary_min"
                min={0}
                max={500000}
                step={1000}
                value={form.salary_min}
                onChange={handleChange}
                className="w-full border rounded px-3 py-2"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">
                Salary Max
              </label>
              <input
                type="number"
                name="salary_max"
                min={0}
                max={500000}
                step={1000}
                value={form.salary_max}
                onChange={handleChange}
                className="w-full border rounded px-3 py-2"
              />
            </div>
          </div>

          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              name="is_active"
              checked={form.is_active}
              onChange={handleChange}
            />
            <label className="text-sm">
              Active Job Posting
            </label>
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">
              Description
            </label>
            <textarea
              name="description"
              value={form.description}
              onChange={handleChange}
              rows={8}
              className="w-full border rounded px-3 py-2"
            />
          </div>

          {error && (
            <p className="text-sm text-red-600">{error}</p>
          )}

          <div className="flex gap-3">
            <button
              onClick={handleSave}
              disabled={saving}
              className="px-4 py-2 bg-black text-white rounded disabled:opacity-50"
            >
              {saving ? "Saving..." : "Save Changes"}
            </button>

            <button
              className="px-4 py-2 border rounded"
              onClick={() => navigate("/jobs")}
            >
              Cancel
            </button>
          </div>

        </div>
      </div>
    </AdminLayout>
  )
}
