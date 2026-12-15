import type { CourseSummary } from '../types'

interface CourseCardProps {
  course: CourseSummary
  index: number
  onOpen: (id: string) => void
}

export function CourseCard({ course, index, onOpen }: CourseCardProps) {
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
      <div className="flex items-start gap-3">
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
        <span style={{ color: 'var(--tg-hint)' }} aria-hidden>
          ›
        </span>
      </div>
    </button>
  )
}
