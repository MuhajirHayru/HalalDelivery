import { type ClassValue, clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'
import { useConfigStore } from '@/store/config-store'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatCurrency(amount: number, currency?: string): string {
  const resolvedCurrency = currency || useConfigStore.getState().config.currency || 'ETB'
  try {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: resolvedCurrency,
    }).format(amount)
  } catch {
    return `${resolvedCurrency} ${amount.toFixed(2)}`
  }
}

export function formatDistance(distance: number): string {
  return distance < 1 ? `${Math.round(distance * 1000)}m` : `${distance.toFixed(1)} km`
}

export function timeAgo(dateInput: string | number): string {
  const date = typeof dateInput === 'string' ? new Date(dateInput) : new Date(dateInput * 1000)
  const now = new Date()
  const seconds = Math.floor((now.getTime() - date.getTime()) / 1000)

  if (seconds < 60) return 'just now'
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`
  if (seconds < 604800) return `${Math.floor(seconds / 86400)}d ago`
  return date.toLocaleDateString()
}

export function formatDuration(minutes: number): string {
  if (minutes < 60) return `${minutes} min`
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  return `${hours}h ${mins}m`
}