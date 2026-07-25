import { Star } from 'lucide-react'
import { cn } from '@/lib/utils'

interface RatingProps {
  value: number
  count?: number
  onChange?: (value: number) => void
  size?: number
}

function Rating({ value, count, onChange, size = 16 }: RatingProps) {
  return (
    <div className="flex items-center gap-1">
      {[1, 2, 3, 4, 5].map((star) => (
        <button
          key={star}
          type="button"
          onClick={() => onChange?.(star)}
          className={cn(
            'transition-colors',
            !onChange && 'cursor-default'
          )}
        >
          <Star
            className={cn(
              star <= value ? 'fill-yellow-400 text-yellow-400' : 'text-muted-foreground'
            )}
            style={{ width: size, height: size }}
          />
        </button>
      ))}
      {count !== undefined && (
        <span className="text-xs text-muted-foreground ml-1">({count})</span>
      )}
    </div>
  )
}

export { Rating }
