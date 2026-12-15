import { useEffect, useState } from 'react'
import { fetchMaterial, updateMaterialStatus } from '../api/client'
import {
  TAB_LABELS,
  type MaterialDetail as MaterialDetailType,
  type MaterialStatus,
  type MaterialType,
} from '../types'
import { PdfPreview } from './PdfPreview'
import { StatusToggle } from './StatusToggle'

interface MaterialDetailProps {
  materialId: string
  accent: string
  onClose: () => void
  onOpenRelated: (materialId: string) => void
  onStatusChanged?: (materialId: string, status: MaterialStatus) => void
}

const TYPE_BADGE: Record<MaterialType, string> = {
  ubungsblatt: 'Übungsblatt',
  vorlesung: 'Vorlesung',
  ubung: 'Übung',
  tutorium: 'Tutorium',
}

export function MaterialDetail({
  materialId,
  accent,
  onClose,
  onOpenRelated,
  onStatusChanged,
}: MaterialDetailProps) {
  const [data, setData] = useState<MaterialDetailType | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    setError(null)

    fetchMaterial(materialId)
      .then((m) => {
        if (!cancelled) setData(m)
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
  }, [materialId])

  async function handleStatus(next: MaterialStatus) {
    if (!data || saving) return
    setSaving(true)
    try {
      await updateMaterialStatus(data.id, next)
      setData({ ...data, status: next })
      onStatusChanged?.(data.id, next)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Status update failed')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-center sm:items-center"
      role="dialog"
      aria-modal="true"
    >
      <button
        type="button"
        className="absolute inset-0 bg-black/40 backdrop-blur-[2px]"
        aria-label="Закрыть"
        onClick={onClose}
      />

      <div
        className="animate-sheet-in relative z-10 flex max-h-[92vh] w-full max-w-lg flex-col overflow-hidden rounded-t-[20px] sm:rounded-[20px]"
        style={{ background: 'var(--tg-secondary-bg)' }}
      >
        <div className="flex items-center justify-between px-4 pb-2 pt-3">
          <div
            className="mx-auto h-1 w-10 rounded-full sm:hidden"
            style={{ background: 'var(--tg-hint)', opacity: 0.35 }}
          />
        </div>

        <div className="flex items-start justify-between gap-3 px-4 pb-3">
          <div className="min-w-0">
            {data && (
              <span
                className="mb-1 inline-block rounded-md px-2 py-0.5 text-[11px] font-semibold uppercase tracking-wide"
                style={{
                  background: `color-mix(in srgb, ${accent} 16%, transparent)`,
                  color: accent,
                }}
              >
                {TYPE_BADGE[data.material_type]}
              </span>
            )}
            <h2 className="text-[18px] font-semibold leading-tight tracking-tight">
              {loading ? 'Laden…' : (data?.title ?? 'Material')}
            </h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-[16px]"
            style={{
              background: 'color-mix(in srgb, var(--tg-hint) 14%, transparent)',
              color: 'var(--tg-hint)',
            }}
            aria-label="Закрыть"
          >
            ✕
          </button>
        </div>

        <div className="scroll-hide flex-1 overflow-y-auto px-4 pb-[calc(16px+var(--safe-bottom))]">
          {error && (
            <div
              className="mb-3 rounded-xl px-3 py-2 text-[13px]"
              style={{
                background: 'color-mix(in srgb, #FF3B30 12%, transparent)',
                color: '#FF3B30',
              }}
            >
              {error}
            </div>
          )}

          {loading && (
            <div
              className="py-16 text-center text-[14px]"
              style={{ color: 'var(--tg-hint)' }}
            >
              Загрузка…
            </div>
          )}

          {data && !loading && (
            <div className="flex flex-col gap-5">
              {data.material_type === 'ubungsblatt' && (
                <section>
                  <h3
                    className="mb-2 text-[13px] font-semibold"
                    style={{ color: 'var(--tg-subtitle)' }}
                  >
                    Status
                  </h3>
                  <StatusToggle
                    status={data.status}
                    accent={accent}
                    disabled={saving}
                    onChange={handleStatus}
                  />
                </section>
              )}

              {data.summary.length > 0 && (
                <section>
                  <h3
                    className="mb-2 text-[13px] font-semibold"
                    style={{ color: 'var(--tg-subtitle)' }}
                  >
                    Ключевые темы
                  </h3>
                  <ul className="flex flex-col gap-2">
                    {data.summary.map((line) => (
                      <li
                        key={line}
                        className="flex gap-2 rounded-xl px-3 py-2.5 text-[14px] leading-snug"
                        style={{ background: 'var(--tg-bg)' }}
                      >
                        <span style={{ color: accent }}>•</span>
                        <span>{line}</span>
                      </li>
                    ))}
                  </ul>
                </section>
              )}

              {data.material_type === 'ubungsblatt' &&
                data.prerequisites.length > 0 && (
                  <section>
                    <h3
                      className="mb-2 text-[13px] font-semibold"
                      style={{ color: 'var(--tg-subtitle)' }}
                    >
                      Что изучить перед решением
                    </h3>
                    <ul className="flex flex-col gap-2">
                      {data.prerequisites.map((p) => (
                        <li key={p.material_id}>
                          <div
                            className="flex w-full items-start gap-3 rounded-xl px-3 py-3"
                            style={{ background: 'var(--tg-bg)' }}
                          >
                            <button
                              type="button"
                              onClick={() => {
                                if (p.pdf_url) {
                                  window.open(
                                    p.pdf_url,
                                    '_blank',
                                    'noopener,noreferrer',
                                  )
                                } else {
                                  onOpenRelated(p.material_id)
                                }
                              }}
                              className="flex min-w-0 flex-1 items-start gap-3 text-left"
                            >
                              <span
                                className="mt-0.5 rounded-md px-1.5 py-0.5 text-[10px] font-bold uppercase"
                                style={{
                                  background: `color-mix(in srgb, ${accent} 18%, transparent)`,
                                  color: accent,
                                }}
                              >
                                {TAB_LABELS[p.material_type].slice(0, 3)}
                              </span>
                              <div className="min-w-0 flex-1">
                                <div className="text-[14px] font-medium leading-snug">
                                  {p.title}
                                </div>
                                <div
                                  className="mt-0.5 text-[12px]"
                                  style={{ color: 'var(--tg-hint)' }}
                                >
                                  {[p.slide_hint, p.task_hint]
                                    .filter(Boolean)
                                    .join(' · ')}
                                </div>
                                {p.reason && (
                                  <div
                                    className="mt-1 text-[12px] leading-snug"
                                    style={{ color: 'var(--tg-subtitle)' }}
                                  >
                                    {p.reason}
                                  </div>
                                )}
                              </div>
                            </button>
                            <button
                              type="button"
                              onClick={() => onOpenRelated(p.material_id)}
                              className="mt-0.5 shrink-0 rounded-lg px-2 py-1 text-[12px]"
                              style={{
                                background:
                                  'color-mix(in srgb, var(--tg-hint) 14%, transparent)',
                                color: 'var(--tg-hint)',
                              }}
                              aria-label="Открыть карточку материала"
                            >
                              ›
                            </button>
                          </div>
                        </li>
                      ))}
                    </ul>
                  </section>
                )}

              <section>
                <h3
                  className="mb-2 text-[13px] font-semibold"
                  style={{ color: 'var(--tg-subtitle)' }}
                >
                  PDF
                </h3>
                <PdfPreview
                  title={data.title}
                  pages={data.pages}
                  pdfUrl={data.pdf_url}
                  accent={accent}
                />
              </section>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
