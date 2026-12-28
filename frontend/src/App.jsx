import { Navigate, Route, Routes } from 'react-router-dom'
import AppLayout from './layouts/AppLayout.jsx'
import Landing from './pages/Landing.jsx'
import Dashboard from './pages/Dashboard.jsx'
import JobTrends from './pages/JobTrends.jsx'
import SkillGap from './pages/SkillGap.jsx'
import Recommendations from './pages/Recommendations.jsx'
import Roadmap from './pages/Roadmap.jsx'
import Profile from './pages/Profile.jsx'
import Resume from './pages/Resume.jsx'
import JobDemandForecast from './pages/JobDemandForecast.jsx'
import SkillDemandForecast from './pages/SkillDemandForecast.jsx'
import DataCollection from './pages/DataCollection.jsx'
import DataCleaning from './pages/DataCleaning.jsx'
import SkillExtraction from './pages/SkillExtraction.jsx'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route element={<AppLayout />}>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/data" element={<DataCollection />} />
        <Route path="/cleaning" element={<DataCleaning />} />
        <Route path="/extraction" element={<SkillExtraction />} />
        <Route path="/trends" element={<JobTrends />} />
        <Route path="/skill-gap" element={<SkillGap />} />
        <Route path="/recommendations" element={<Recommendations />} />
        <Route path="/roadmap" element={<Roadmap />} />
        <Route path="/resume" element={<Resume />} />
        <Route path="/assistant" element={<Navigate to="/dashboard" replace />} />
        <Route path="/demand-forecast" element={<JobDemandForecast />} />
        <Route path="/skill-forecast" element={<SkillDemandForecast />} />
        <Route path="/profile" element={<Profile />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
