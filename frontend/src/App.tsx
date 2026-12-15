import { useCallback } from 'react'
import {
  Navigate,
  Route,
  Routes,
  useLocation,
  useNavigate,
  useParams,
} from 'react-router-dom'
import { useTelegram } from './hooks/useTelegram'
import { CoursePage } from './pages/CoursePage'
import { HomePage } from './pages/HomePage'

function CourseRoute() {
  const { courseId } = useParams<{ courseId: string }>()
  if (!courseId) return <Navigate to="/" replace />
  return <CoursePage courseId={courseId} />
}

export default function App() {
  const navigate = useNavigate()
  const location = useLocation()

  const onBack = useCallback(() => {
    navigate(-1)
  }, [navigate])

  const showBack = location.pathname.startsWith('/course/')
  useTelegram(showBack ? onBack : undefined)

  return (
    <div className="mx-auto min-h-[100dvh] max-w-lg">
      <Routes>
        <Route
          path="/"
          element={
            <HomePage onOpenCourse={(id) => navigate(`/course/${id}`)} />
          }
        />
        <Route path="/course/:courseId" element={<CourseRoute />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </div>
  )
}
