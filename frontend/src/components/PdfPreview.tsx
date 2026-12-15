import { useState } from 'react'

interface PdfPreviewProps {
  title: string
  pages: number
  pdfUrl: string | null
  accent: string
}

/**
 * Заглушка встроенного PDF-превью с перелистыванием страниц.
 * Готова к замене на pdf.js / iframe с реальным pdfUrl.
 */
export function PdfPreview({ title, pages, pdfUrl, accent }: PdfPreviewProps) {
  const total = Math.max(1, pages)
  const [page, setPage] = useState(1)

  return (
    <div
      className="overflow-hidden rounded-[var(--radius)]"
      style={{ background: 'var(--tg-bg)' }}
    >
      <div
        className="relative flex aspect-[3/4] flex-col justify-between p-5"
        style={{
          background: `
            linear-gradient(160deg,
              color-mix(in srgb, ${accent} 18%, var(--tg-secondary-bg)),
              var(--tg-secondary-bg) 55%)
          `,
        }}
      >
        <div
          className="absolute inset-4 rounded-lg border border-dashed opacity-40"
          style={{ borderColor: accent }}
        />

        <div className="relative">
          <div
            className="mb-2 text-[11px] font-semibold uppercase tracking-wider"
            style={{ color: accent }}
          >
            PDF Preview
          </div>
          <div className="text-[15px] font-semibold leading-snug">{title}</div>
          {pdfUrl && (
            <div
              className="mt-1 truncate text-[11px]"
              style={{ color: 'var(--tg-hint)' }}
            >
              {pdfUrl}
            </div>
          )}
          {pdfUrl?.startsWith('http') && (
            <button
              type="button"
              className="relative mt-3 rounded-lg px-3 py-2 text-[13px] font-medium text-white"
              style={{ background: accent }}
              onClick={() =>
                window.open(pdfUrl, '_blank', 'noopener,noreferrer')
              }
            >
              Open PDF
            </button>
          )}
        </div>

        <div className="relative text-center">
          <div
            className="mx-auto mb-3 flex h-16 w-12 items-center justify-center rounded-sm shadow-md"
            style={{ background: 'var(--tg-secondary-bg)', color: accent }}
          >
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
              <path
                d="M7 3h7l5 5v13a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z"
                stroke="currentColor"
                strokeWidth="1.6"
              />
              <path
                d="M14 3v5h5"
                stroke="currentColor"
                strokeWidth="1.6"
              />
            </svg>
          </div>
          <div
            className="text-[13px] font-medium tabular-nums"
            style={{ color: 'var(--tg-subtitle)' }}
          >
            Seite {page} / {total}
          </div>
        </div>
      </div>

      <div className="flex items-center justify-between gap-2 px-3 py-2.5">
        <button
          type="button"
          disabled={page <= 1}
          onClick={() => setPage((p) => Math.max(1, p - 1))}
          className="rounded-lg px-3 py-2 text-[13px] font-medium disabled:opacity-35"
          style={{
            background: 'color-mix(in srgb, var(--tg-hint) 12%, transparent)',
          }}
        >
          ← Zurück
        </button>
        <div className="flex gap-1">
          {Array.from({ length: Math.min(total, 5) }, (_, i) => {
            const n = i + 1
            return (
              <button
                key={n}
                type="button"
                onClick={() => setPage(n)}
                className="h-1.5 w-1.5 rounded-full transition"
                style={{
                  background: page === n ? accent : 'var(--tg-hint)',
                  opacity: page === n ? 1 : 0.35,
                }}
                aria-label={`Seite ${n}`}
              />
            )
          })}
        </div>
        <button
          type="button"
          disabled={page >= total}
          onClick={() => setPage((p) => Math.min(total, p + 1))}
          className="rounded-lg px-3 py-2 text-[13px] font-medium disabled:opacity-35"
          style={{
            background: 'color-mix(in srgb, var(--tg-hint) 12%, transparent)',
          }}
        >
          Weiter →
        </button>
      </div>
    </div>
  )
}
