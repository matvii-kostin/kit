import {
  STATUS_LABELS,
  TAB_LABELS,
  type MaterialSummary,
  type MaterialType,
} from '../types'

interface MaterialListProps {
  items: MaterialSummary[]
  type: MaterialType
  accent: string
  onOpen: (id: string) => void
}

function statusDot(status: MaterialSummary['status'], accent: string) {
  if (status === 'done') return accent
  if (status === 'in_progress') return '#FF9F0A'
  return 'color-mix(in srgb, var(--tg-hint) 55%, transparent)'
}

export function MaterialList({
  items,
  type,
  accent,
  onOpen,
}: MaterialListProps) {
  if (!items.length) {
    return (
      <div
        className="animate-fade-up rounded-[var(--radius)] px-4 py-10 text-center text-[14px]"
        style={{
          background: 'var(--tg-secondary-bg)',
          color: 'var(--tg-hint)',
        }}
      >
        Нет материалов типа {TAB_LABELS[type]}
      </div>
    )
  }

  return (
    <ul className="flex flex-col gap-2">
      {items.map((item, index) => (
        <li key={item.id}>
          <button
            type="button"
            onClick={() => onOpen(item.id)}
            className="animate-fade-up flex w-full items-center gap-3 rounded-[var(--radius)] px-3.5 py-3.5 text-left transition active:scale-[0.985]"
            style={{
              background: 'var(--tg-secondary-bg)',
              animationDelay: `${index * 40}ms`,
            }}
          >
            <div
              className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl text-[13px] font-semibold"
              style={{
                background: `color-mix(in srgb, ${accent} 16%, transparent)`,
                color: accent,
              }}
            >
              {item.number}
            </div>
            <div className="min-w-0 flex-1">
              <div className="truncate text-[15px] font-medium">{item.title}</div>
              {type === 'ubungsblatt' && (
                <div
                  className="mt-0.5 text-[12px]"
                  style={{ color: 'var(--tg-hint)' }}
                >
                  {STATUS_LABELS[item.status]}
                </div>
              )}
            </div>
            {type === 'ubungsblatt' && (
              <span
                className="h-2.5 w-2.5 shrink-0 rounded-full"
                style={{ background: statusDot(item.status, accent) }}
                aria-hidden
              />
            )}
            <span style={{ color: 'var(--tg-hint)' }} aria-hidden>
              ›
            </span>
          </button>
        </li>
      ))}
    </ul>
  )
}
