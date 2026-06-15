import { BrowserRouter, Route, Routes } from 'react-router-dom'
import HomePage from './routes/HomePage'
import SessionDetailPage from './routes/SessionDetailPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/sessions/:id" element={<SessionDetailPage />} />
      </Routes>
    </BrowserRouter>
  )
}
