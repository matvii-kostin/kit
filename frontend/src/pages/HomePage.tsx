import { useEffect, useState } from 'react'
import { fetchCourses } from '../api/client'
import { CourseCard } from '../components/CourseCard'
import type { CourseSummary } from '../types'

interface HomePageProps {
  onOpenCourse: (courseId: string) => void
}

export function HomePage({ onOpenCourse }: HomePageProps) {
  const [courses, setCourses] = useState<CourseSummary[]>([])
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let cancelled = false
    fetchCourses()
      .then((data) => {
        if (!cancelled) setCourses(data)
      })
      .catch((e: Error) => {
        if (!cancelled) setError(e.message)
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [])

  return (
    <div className="px-4 pb-[calc(24px+var(--safe-bottom))] pt-[calc(12px+var(--safe-top))]">
      <header className="animate-fade-up mb-5">
        <p
          className="mb-1 text-[13px] font-medium uppercase tracking-[0.08em]"
          style={{ color: 'var(--tg-hint)' }}
        >
          Semester
        </p>
        <h1
          className="text-[28px] font-semibold tracking-tight"
          style={{ fontFamily: 'var(--font-display)' }}
        >
          Meine Kurse
        </h1>
        <p
          className="mt-1 text-[14px] leading-snug"
          style={{ color: 'var(--tg-subtitle)' }}
        >
          Прогресс по Übungsblättern · 4 предмета
        </p>
      </header>

      {loading && (
        <div
          className="py-20 text-center text-[14px]"
          style={{ color: 'var(--tg-hint)' }}
        >
          Загрузка курсов…
        </div>
      )}

      {error && (
        <div
          className="rounded-[var(--radius)] px-4 py-3 text-[14px]"
          style={{
            background: 'color-mix(in srgb, #FF3B30 12%, transparent)',
            color: '#FF3B30',
          }}
        >
          Не удалось загрузить API: {error}
        </div>
      )}

      <div className="flex flex-col gap-3">
        {courses.map((course, index) => (
          <CourseCard
            key={course.id}
            course={course}
            index={index}
            onOpen={onOpenCourse}
          />
        ))}
      </div>
    </div>
  )
}
