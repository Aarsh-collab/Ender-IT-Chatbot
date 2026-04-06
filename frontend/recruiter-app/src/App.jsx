import { BrowserRouter, Routes, Route } from "react-router-dom"
import Dashboard from "./pages/Dashboard"
import Candidates from "./pages/Candidates"
import CandidateDetail from "./pages/CandidateDetail"
import Jobs from "./pages/Jobs"
import JobCreate from "./pages/JobCreate"
import JobDescription from "./pages/JobDescription"


export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Dashboard />} />

        <Route path="/candidates" element={<Candidates />} />
        <Route path="/candidates/:id" element={<CandidateDetail />} />

        <Route path="/jobs" element={<Jobs />} />
        <Route path="/jobs/new" element={<JobCreate />} />
        <Route path="/jobs/:id" element={<JobDescription />} />
      </Routes>
    </BrowserRouter>
  )
}