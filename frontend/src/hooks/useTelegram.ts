import { useEffect, useMemo } from 'react'

/** Минимальные типы Telegram WebApp (без @twa-dev/types). */
interface TelegramThemeParams {
  bg_color?: string
  text_color?: string
  hint_color?: string
  link_color?: string
  button_color?: string
  button_text_color?: string
  secondary_bg_color?: string
  header_bg_color?: string
  section_bg_color?: string
  accent_text_color?: string
  subtitle_text_color?: string
  destructive_text_color?: string
}

interface TelegramBackButton {
  show: () => void
  hide: () => void
  onClick: (cb: () => void) => void
  offClick: (cb: () => void) => void
}

interface TelegramWebApp {
  ready: () => void
  expand: () => void
  close: () => void
  themeParams: TelegramThemeParams
  colorScheme: 'light' | 'dark'
  BackButton: TelegramBackButton
  setHeaderColor?: (color: string) => void
  setBackgroundColor?: (color: string) => void
  HapticFeedback?: {
    impactOccurred: (style: 'light' | 'medium' | 'heavy' | 'rigid' | 'soft') => void
    selectionChanged: () => void
  }
}

declare global {
  interface Window {
    Telegram?: { WebApp?: TelegramWebApp }
  }
}

function applyTheme(tg: TelegramWebApp) {
  const root = document.documentElement
  const t = tg.themeParams

  const map: Record<string, string | undefined> = {
    '--tg-bg': t.bg_color,
    '--tg-text': t.text_color,
    '--tg-hint': t.hint_color,
    '--tg-link': t.link_color,
    '--tg-button': t.button_color,
    '--tg-button-text': t.button_text_color,
    '--tg-secondary-bg': t.secondary_bg_color,
    '--tg-header-bg': t.header_bg_color,
    '--tg-section-bg': t.section_bg_color,
    '--tg-accent': t.accent_text_color,
    '--tg-subtitle': t.subtitle_text_color,
  }

  for (const [key, value] of Object.entries(map)) {
    if (value) root.style.setProperty(key, value)
  }

  root.dataset.theme = tg.colorScheme
}

/**
 * Инициализация Telegram Mini App + нативная BackButton.
 * Вне Telegram работает с fallback-темой (локальная разработка).
 */
export function useTelegram(onBack?: () => void) {
  const tg = useMemo(() => window.Telegram?.WebApp, [])

  useEffect(() => {
    if (!tg) return
    tg.ready()
    tg.expand()
    applyTheme(tg)
    tg.setHeaderColor?.(tg.themeParams.bg_color ?? '#ffffff')
    tg.setBackgroundColor?.(tg.themeParams.bg_color ?? '#ffffff')
  }, [tg])

  useEffect(() => {
    if (!tg || !onBack) {
      tg?.BackButton.hide()
      return
    }

    const handler = () => {
      tg.HapticFeedback?.impactOccurred('light')
      onBack()
    }

    tg.BackButton.show()
    tg.BackButton.onClick(handler)
    return () => {
      tg.BackButton.offClick(handler)
      tg.BackButton.hide()
    }
  }, [tg, onBack])

  return {
    tg,
    isTelegram: Boolean(tg),
    haptic: (style: 'light' | 'medium' | 'soft' = 'light') => {
      tg?.HapticFeedback?.impactOccurred(style)
    },
    selectionHaptic: () => tg?.HapticFeedback?.selectionChanged(),
  }
}
