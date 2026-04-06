import { useState } from "react"
import { useNavigate } from "react-router-dom"
import AdminLayout from "../layout/AdminLayout"
import { createJob } from "../api/admin"

export default function JobCreate() {
  const navigate = useNavigate()

  const [form, setForm] = useState({
    title: "",
    company: "",
    description: "",
    salary_min: 0,
    salary_max: 0,
    location: "",
    is_active: true,
    apply_url: "",
  })

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  function handleChange(e) {
    const { name, value, type, checked } = e.target

    setForm({
      ...form,
      [name]: type === "checkbox" ? checked : type === "number" ? Number(value) : value,
    })
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setLoading(true)
    setError(null)

    if (form.salary_min > form.salary_max) {
      setError("Salary min cannot be greater than salary max")
      setLoading(false)
      return
    }

    try {
      await createJob(form)
      navigate("/jobs")
    } catch (err) {
      console.error(err)
      setError("Failed to create job")
      setLoading(false)
    }
  }

  return (
    <AdminLayout>
      <div className="max-w-3xl space-y-6">

        <h1 className="text-2xl font-semibold">Create Job</h1>

        <form onSubmit={handleSubmit} className="space-y-4">

          <div>
            <label className="block text-sm font-medium mb-1">
              Job Title
            </label>
            <input
              name="title"
              value={form.title}
              onChange={handleChange}
              required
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
              required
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
              required
              className="w-full border rounded px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">
              Apply Link
            </label>
            <input
              name="apply_url"
              type="url"
              placeholder="https://company.com/apply"
              value={form.apply_url}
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
              Job Description
            </label>
            <textarea
              name="description"
              value={form.description}
              onChange={handleChange}
              rows={6}
              className="w-full border rounded px-3 py-2"
            />
          </div>

          {error && (
            <p className="text-sm text-red-600">{error}</p>
          )}

          <div className="flex gap-3">
            <button
              type="submit"
              disabled={loading}
              className="px-4 py-2 bg-black text-white rounded disabled:opacity-50"
            >
              {loading ? "Creating..." : "Create Job"}
            </button>

            <button
              type="button"
              className="px-4 py-2 border rounded"
              onClick={() => navigate("/jobs")}
            >
              Cancel
            </button>
          </div>

        </form>
      </div>
    </AdminLayout>
  )
}
