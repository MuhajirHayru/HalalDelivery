import * as React from 'react'
import { cva } from 'class-variance-authority'
import { cn } from '@/lib/utils'

interface TabsProps {
  defaultValue?: string
  value?: string
  onValueChange?: (value: string) => void
  children: React.ReactNode
  className?: string
}

function Tabs({ defaultValue = '', value, onValueChange, children, className }: TabsProps) {
  const [internalValue, setInternalValue] = React.useState(defaultValue)
  const currentValue = value ?? internalValue

  const handleChange = (newValue: string) => {
    setInternalValue(newValue)
    onValueChange?.(newValue)
  }

  return (
    <div className={cn('w-full', className)}>
      {React.Children.map(children, (child) => {
        if (!React.isValidElement(child)) return child
        return React.cloneElement(child as React.ReactElement<{ value?: string; activeValue?: string; onChange?: (value: string) => void }>, {
          activeValue: currentValue,
          onChange: handleChange,
        })
      })}
    </div>
  )
}

const tabsListVariants = cva(
  'inline-flex h-9 items-center justify-center rounded-lg bg-muted p-1 text-muted-foreground gap-1',
  {
    variants: {},
    defaultVariants: {},
  }
)

interface TabsListProps extends Omit<React.HTMLAttributes<HTMLDivElement>, 'onChange'> {
  activeValue?: string
  onChange?: (value: string) => void
}

function TabsList({ className, activeValue, onChange, ...props }: TabsListProps) {
  void activeValue
  void onChange
  return <div className={cn(tabsListVariants(), className)} {...props} />
}

interface TabsTriggerProps extends Omit<React.ButtonHTMLAttributes<HTMLButtonElement>, 'onChange'> {
  value: string
  activeValue?: string
  onChange?: (value: string) => void
}

function TabsTrigger({ value, activeValue, onChange, className, ...props }: TabsTriggerProps) {
  const isActive = activeValue === value
  return (
    <button
      className={cn(
        'inline-flex items-center justify-center whitespace-nowrap rounded-md px-3 py-1 text-sm font-medium transition-all',
        'focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50',
        isActive ? 'bg-background text-foreground shadow-sm' : 'hover:bg-background/50',
        className
      )}
      onClick={() => onChange?.(value)}
      type="button"
      {...props}
    />
  )
}

const tabsContentVariants = cva('', {
  variants: {},
  defaultVariants: {},
})

interface TabsContentProps extends Omit<React.HTMLAttributes<HTMLDivElement>, 'onChange'> {
  value: string
  activeValue?: string
  onChange?: (value: string) => void
}

function TabsContent({ value, activeValue, onChange, className, ...props }: TabsContentProps) {
  void onChange
  if (activeValue !== value) return null
  return <div className={cn(tabsContentVariants(), className)} {...props} />
}

export { Tabs, TabsList, TabsTrigger, TabsContent }
