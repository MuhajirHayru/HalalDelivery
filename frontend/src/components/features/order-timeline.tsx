import { CheckCircle2, Circle, Package, ChefHat, Bike, Home } from 'lucide-react'
import { cn } from '@/lib/utils'

interface TimelineProps {
  status: string
  steps: { label: string; completed: boolean; active: boolean }[]
}

function OrderTimeline({ status, steps }: TimelineProps) {
  return (
    <div className="relative">
      {steps.map((step, index) => (
        <div key={step.label} className="flex gap-4 pb-6 last:pb-0">
          <div className="flex flex-col items-center">
            <div className={cn(
              'flex h-8 w-8 items-center justify-center rounded-full border-2',
              step.completed ? 'border-primary bg-primary text-primary-foreground' :
                step.active ? 'border-primary text-primary bg-background' :
                  'border-muted-foreground/30 text-muted-foreground'
            )}>
              {step.completed ? (
                <CheckCircle2 className="h-4 w-4" />
              ) : (
                <Circle className="h-4 w-4" />
              )}
            </div>
            {index < steps.length - 1 && (
              <div className={cn(
                'w-px flex-1 my-1',
                step.completed ? 'bg-primary' : 'bg-muted'
              )} />
            )}
          </div>
          <div className="pt-1">
            <p className={cn(
              'text-sm font-medium',
              step.active || step.completed ? 'text-foreground' : 'text-muted-foreground'
            )}>
              {step.label}
            </p>
          </div>
        </div>
      ))}
    </div>
  )
}

export { OrderTimeline }
