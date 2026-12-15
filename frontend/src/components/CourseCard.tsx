import type { CourseSummary } from '../types'
import { ProgressBar } from './ProgressBar'

interface CourseCardProps {
  course: CourseSummary
  index: number
  onOpen: (id: string) => void
}

export function CourseCard({ course, index, onOpen }: CourseCardProps) {
  const pct = Math.round(course.progress * 100)

  return (
    <button
      type="button"
      onClick={() => onOpen(course.id)}
      className="animate-fade-up group w-full rounded-[var(--radius)] p-4 text-left transition active:scale-[0.98]"
      style={{
        background: 'var(--tg-secondary-bg)',
        animationDelay: `${index * 60}ms`,
        boxShadow: '0 1px 2px color-mix(in srgb, var(--tg-text) 6%, transparent)',
      }}
    >
      <div className="mb-3 flex items-start gap-3">
        <div
          className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl text-sm font-semibold text-white"
          style={{ background: course.color }}
        >
          {course.code.slice(0, 2).toUpperCase()}
        </div>
        <div className="min-w-0 flex-1">
          <div className="truncate text-[15px] font-semibold tracking-tight">
            {course.code}
          </div>
          <div
            className="mt-0.5 line-clamp-2 text-[13px] leading-snug"
            style={{ color: 'var(--tg-subtitle)' }}
          >
            {course.title}
          </div>
        </div>
        <span
          className="shrink-0 text-[13px] font-medium tabular-nums"
          style={{ color: course.color }}
        >
          {pct}%
        </span>
      </div>

      <ProgressBar value={course.progress} color={course.color} />

      <div
        className="mt-2 text-[12px]"
        style={{ color: 'var(--tg-hint)' }}
      >
        {course.done_ubungsblaetter}/{course.total_ubungsblaetter} Übungsblätter
      </div>
    </button>
  )
}
