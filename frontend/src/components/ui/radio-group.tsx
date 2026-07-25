import * as React from 'react'
import { cn } from '@/lib/utils'

interface RadioGroupProps extends React.HTMLAttributes<HTMLDivElement> {
  value?: string
  onValueChange?: (value: string) => void
}

function RadioGroup({ className, value, onValueChange, children, ...props }: RadioGroupProps) {
  return (
    <div className={cn('grid gap-2', className)} {...props}>
      {React.Children.map(children, (child) => {
        if (!React.isValidElement(child)) return child
        const childProps = child.props as { value?: string }
        return React.cloneElement(child as React.ReactElement<{ checked?: boolean; onChange?: () => void }>, {
          checked: childProps.value === value,
          onChange: () => onValueChange?.(childProps.value || ''),
        })
      })}
    </div>
  )
}

interface RadioGroupItemProps extends Omit<React.ButtonHTMLAttributes<HTMLButtonElement>, 'onChange'> {
  value: string
  checked?: boolean
  onChange?: () => void
}

function RadioGroupItem({ className, checked, onChange, ...props }: RadioGroupItemProps) {
  return (
    <button
      type="button"
      role="radio"
      aria-checked={checked}
      onClick={onChange}
      className={cn(
        'aspect-square h-4 w-4 rounded-full border border-primary text-primary ring-offset-background focus:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50',
        checked && 'border-primary text-primary',
        className
      )}
      {...props}
    >
      {checked && <span className="flex h-full w-full items-center justify-center">{/* inner dot could be added here */}</span>}
    </button>
  )
}

export { RadioGroup, RadioGroupItem }
