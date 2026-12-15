import { TABS, TAB_LABELS, type MaterialType } from '../types'

interface TabBarProps {
  active: MaterialType
  onChange: (tab: MaterialType) => void
  accent: string
  counts: Partial<Record<MaterialType, number>>
}

export function TabBar({ active, onChange, accent, counts }: TabBarProps) {
  return (
    <div
      className="scroll-hide -mx-4 flex gap-1 overflow-x-auto px-4 pb-1"
      role="tablist"
    >
      {TABS.map((tab) => {
        const isActive = tab === active
        return (
          <button
            key={tab}
            type="button"
            role="tab"
            aria-selected={isActive}
            onClick={() => onChange(tab)}
            className="shrink-0 rounded-full px-3.5 py-2 text-[13px] font-medium transition-colors"
            style={
              isActive
                ? { background: accent, color: '#fff' }
                : {
                    background:
                      'color-mix(in srgb, var(--tg-hint) 14%, transparent)',
                    color: 'var(--tg-text)',
                  }
            }
          >
            {TAB_LABELS[tab]}
            {typeof counts[tab] === 'number' && (
              <span className="ml-1.5 opacity-70">{counts[tab]}</span>
            )}
          </button>
        )
      })}
    </div>
  )
}
