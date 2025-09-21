import React from 'react'
import { Routes, Route } from 'react-router-dom'
import ProjectList from './pages/ProjectList'
import FlowchartDesigner from './pages/FlowchartDesigner'

function App() {
  return (
    <Routes>
      <Route path="/" element={<ProjectList />} />
      <Route path="/designer/:projectId" element={<FlowchartDesigner />} />
    </Routes>
  )
}

export default App
