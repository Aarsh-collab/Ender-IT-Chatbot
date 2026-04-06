const API_BASE = "http://127.0.0.1:8000"

const ADMIN_HEADERS = {
  "X-Admin-Key": import.meta.env.VITE_ADMIN_KEY,
}

export async function getCandidates(params = {}) {
  const query = new URLSearchParams()

  if (params.q) query.append("q", params.q)
  if (params.completed === true) query.append("completed", "true")
  if (params.missing === true) query.append("missing", "true")

  const url =
    query.toString().length > 0
      ? `${API_BASE}/admin/users?${query.toString()}`
      : `${API_BASE}/admin/users`

  const res = await fetch(url, {
    headers: ADMIN_HEADERS,
  })

  if (!res.ok) {
    throw new Error("Failed to fetch candidates")
  }

  return res.json()
}

export async function getCandidate(id) {
  const res = await fetch(`${API_BASE}/admin/users/${id}`, {
    headers: ADMIN_HEADERS,
  })

  if (!res.ok) {
    throw new Error("Failed to fetch candidate")
  }

  return res.json()
}

export async function deleteCandidate(id) {
  const res = await fetch(`${API_BASE}/admin/users/${id}`, {
    method: "DELETE",
    headers: ADMIN_HEADERS,
  })

  if (!res.ok) {
    throw new Error("Failed to delete candidate")
  }

  return true
}

export async function deleteIncompleteCandidates() {
  const res = await fetch(`${API_BASE}/admin/users/cleanup`, {
    method: "DELETE",
    headers: ADMIN_HEADERS,
  })

  if (!res.ok) {
    throw new Error("Failed to cleanup candidates")
  }

  return res.json()
}

export async function getJobs() {
  const res = await fetch(`${API_BASE}/admin/jobs`, {
    headers: ADMIN_HEADERS,
  })

  if (!res.ok) {
    throw new Error("Failed to fetch jobs")
  }

  return res.json()
}

export async function deleteJob(id) {
  const res = await fetch(`${API_BASE}/admin/jobs/${id}`, {
    method: "DELETE",
    headers: ADMIN_HEADERS,
  })

  if (!res.ok) {
    throw new Error("Failed to delete job")
  }

  return true
}

export async function createJob(data) {
  const res = await fetch(`${API_BASE}/admin/jobs`, {
    method: "POST",
    headers: {
      ...ADMIN_HEADERS,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  })

  if (!res.ok) {
    throw new Error("Failed to create job")
  }

  return res.json()
}

export async function getJob(id) {
  const res = await fetch(`${API_BASE}/admin/jobs/${id}`, {
    headers: ADMIN_HEADERS,
  })

  if (!res.ok) {
    throw new Error("Failed to fetch job")
  }

  return res.json()
}

export async function updateJob(id, data) {
  const res = await fetch(`${API_BASE}/admin/jobs/${id}`, {
    method: "PUT",
    headers: {
      ...ADMIN_HEADERS,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  })

  if (!res.ok) {
    throw new Error("Failed to update job")
  }

  return res.json()
}

export async function getDashboardStats() {
  const res = await fetch(`${API_BASE}/admin/dashboard`, {
    headers: ADMIN_HEADERS,
  })

  if (!res.ok) {
    throw new Error("Failed to fetch dashboard stats")
  }

  return res.json()
}

