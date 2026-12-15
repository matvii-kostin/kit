import {
  STATUS_LABELS,
  type MaterialStatus,
} from '../types'

const ORDER: MaterialStatus[] = ['todo', 'in_progress', 'done']

interface StatusToggleProps {
  status: MaterialStatus
  accent: string
  disabled?: boolean
  onChange: (next: MaterialStatus) => void
}

export function StatusToggle({
  status,
  accent,
  disabled,
  onChange,
}: StatusToggleProps) {
  return (
    <div
      className="grid grid-cols-3 gap-1 rounded-xl p-1"
      style={{
        background: 'color-mix(in srgb, var(--tg-hint) 12%, transparent)',
      }}
    >
      {ORDER.map((s) => {
        const active = s === status
        return (
          <button
            key={s}
            type="button"
            disabled={disabled}
            onClick={() => onChange(s)}
            className="rounded-lg px-2 py-2 text-[12px] font-medium transition disabled:opacity-50"
            style={
              active
                ? {
                    background: s === 'done' ? accent : 'var(--tg-secondary-bg)',
                    color: s === 'done' ? '#fff' : 'var(--tg-text)',
                    boxShadow:
                      s === 'done'
                        ? 'none'
                        : '0 1px 2px color-mix(in srgb, var(--tg-text) 8%, transparent)',
                  }
                : { color: 'var(--tg-hint)' }
            }
          >
            {STATUS_LABELS[s]}
          </button>
        )
      })}
    </div>
  )
}
