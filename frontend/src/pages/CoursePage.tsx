import { useCallback, useEffect, useMemo, useState } from 'react'
import { fetchCourse } from '../api/client'
import { MaterialDetail } from '../components/MaterialDetail'
import { MaterialList } from '../components/MaterialList'
import { ProgressBar } from '../components/ProgressBar'
import { TabBar } from '../components/TabBar'
import type {
  CourseDetail,
  MaterialStatus,
  MaterialType,
} from '../types'

interface CoursePageProps {
  courseId: string
}

export function CoursePage({ courseId }: CoursePageProps) {
  const [course, setCourse] = useState<CourseDetail | null>(null)
  const [tab, setTab] = useState<MaterialType>('ubungsblatt')
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)

  const load = useCallback(() => {
    setLoading(true)
    setError(null)
    return fetchCourse(courseId)
      .then(setCourse)
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false))
  }, [courseId])

  useEffect(() => {
    void load()
  }, [load])

  const counts = useMemo(() => {
    if (!course) return {}
    return Object.fromEntries(
      Object.entries(course.materials).map(([k, v]) => [k, v.length]),
    ) as Partial<Record<MaterialType, number>>
  }, [course])

  const progress = useMemo(() => {
    if (!course) return { done: 0, total: 0, value: 0 }
    const blaetter = course.materials.ubungsblatt ?? []
    const done = blaetter.filter((m) => m.status === 'done').length
    const total = blaetter.length
    return { done, total, value: total ? done / total : 0 }
  }, [course])

  function handleStatusChanged(materialId: string, status: MaterialStatus) {
    setCourse((prev) => {
      if (!prev) return prev
      const nextMaterials = { ...prev.materials }
      for (const key of Object.keys(nextMaterials) as MaterialType[]) {
        nextMaterials[key] = nextMaterials[key].map((m) =>
          m.id === materialId ? { ...m, status } : m,
        )
      }
      return { ...prev, materials: nextMaterials }
    })
  }

  const accent = course?.color ?? '#2AABEE'
  const items = course?.materials[tab] ?? []

  return (
    <div className="px-4 pb-[calc(24px+var(--safe-bottom))] pt-[calc(8px+var(--safe-top))]">
      {loading && !course && (
        <div
          className="py-20 text-center text-[14px]"
          style={{ color: 'var(--tg-hint)' }}
        >
          Загрузка…
        </div>
      )}

      {error && (
        <div
          className="mb-4 rounded-[var(--radius)] px-4 py-3 text-[14px]"
          style={{
            background: 'color-mix(in srgb, #FF3B30 12%, transparent)',
            color: '#FF3B30',
          }}
        >
          {error}
        </div>
      )}

      {course && (
        <>
          <header className="animate-fade-up mb-4">
            <div
              className="mb-2 inline-flex items-center gap-2 rounded-full px-2.5 py-1 text-[12px] font-semibold"
              style={{
                background: `color-mix(in srgb, ${accent} 16%, transparent)`,
                color: accent,
              }}
            >
              <span
                className="h-2 w-2 rounded-full"
                style={{ background: accent }}
              />
              {course.code}
            </div>
            <h1
              className="text-[24px] font-semibold tracking-tight"
              style={{ fontFamily: 'var(--font-display)' }}
            >
              {course.title}
            </h1>
            <div className="mt-3">
              <div className="mb-1.5 flex justify-between text-[12px]">
                <span style={{ color: 'var(--tg-hint)' }}>
                  Übungsblätter
                </span>
                <span className="font-medium tabular-nums" style={{ color: accent }}>
                  {progress.done}/{progress.total}
                </span>
              </div>
              <ProgressBar value={progress.value} color={accent} />
            </div>
          </header>

          <div className="mb-4">
            <TabBar
              active={tab}
              onChange={setTab}
              accent={accent}
              counts={counts}
            />
          </div>

          <MaterialList
            key={tab}
            items={items}
            type={tab}
            accent={accent}
            onOpen={setSelectedId}
          />
        </>
      )}

      {selectedId && (
        <MaterialDetail
          materialId={selectedId}
          accent={accent}
          onClose={() => setSelectedId(null)}
          onOpenRelated={setSelectedId}
          onStatusChanged={handleStatusChanged}
        />
      )}
    </div>
  )
}
