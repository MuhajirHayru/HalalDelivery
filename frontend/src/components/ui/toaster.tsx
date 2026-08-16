import { useToast } from '@/components/ui/toast'

export function Toaster() {
  const { toasts, dismiss } = useToast()

  if (!toasts.length) return null

  return (
    <div className="fixed bottom-4 right-4 z-[100] flex flex-col gap-2 max-w-sm">
      {toasts.map((t) => (
        <div
          key={t.id}
          className="bg-background border rounded-lg shadow-lg p-4 animate-in slide-in-from-bottom-5"
          role="alert"
        >
          {t.title && (
            <div className="text-sm font-semibold">{t.title}</div>
          )}
          {t.description && (
            <div className="text-sm text-muted-foreground mt-1">{t.description}</div>
          )}
          <button
            onClick={() => dismiss(t.id)}
            className="absolute top-2 right-2 text-muted-foreground hover:text-foreground text-xs"
          >
            ✕
          </button>
        </div>
      ))}
    </div>
  )
}
