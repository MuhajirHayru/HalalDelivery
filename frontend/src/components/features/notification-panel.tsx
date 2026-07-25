import { useState, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Button } from '@/components/ui/button'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Bell, Check, Trash2 } from 'lucide-react'
import { cn, formatDistance } from '@/lib/utils'
import { api } from '@/lib/axios'
import { Link } from 'react-router-dom'

function NotificationPanel() {
  const [open, setOpen] = useState(false)

  const { data: notifications, isLoading } = useQuery({
    queryKey: ['notifications'],
    queryFn: async () => {
      const response = await api.get('/notifications/')
      return response.data.results
    },
  })

  const unreadCount = notifications?.filter((n: { read: boolean }) => !n.read).length || 0

  return (
    <div className="relative">
      <Button
        variant="ghost"
        size="icon"
        className="relative"
        onClick={() => setOpen(!open)}
      >
        <Bell className="h-5 w-5" />
        {unreadCount > 0 && (
          <span className="absolute -top-1 -right-1 h-4 w-4 rounded-full bg-destructive text-xs text-white flex items-center justify-center">
            {unreadCount}
          </span>
        )}
      </Button>

      {open && (
        <div className="absolute right-0 top-full mt-2 w-80 glass rounded-xl shadow-lg z-50">
          <div className="flex items-center justify-between p-3 border-b border-border">
            <h3 className="font-semibold text-sm">Notifications</h3>
            <Button variant="ghost" size="icon" className="h-8 w-8">
              <Check className="h-4 w-4" />
            </Button>
          </div>
          <ScrollArea className="h-80">
            {isLoading ? (
              <div className="p-3 text-sm text-muted-foreground">Loading...</div>
            ) : (
              <div className="divide-y divide-border">
                {notifications?.length === 0 ? (
                  <div className="p-3 text-sm text-muted-foreground text-center">No notifications</div>
                ) : (
                  notifications?.map((notification: { id: number; title: string; message: string; read: boolean; created_at: string; link?: string }) => (
                    <Link
                      key={notification.id}
                      to={notification.link || '#'}
                      className={cn(
                        'block p-3 hover:bg-accent transition-colors',
                        !notification.read && 'bg-primary/5'
                      )}
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div className="space-y-1">
                          <p className="text-sm font-medium">{notification.title}</p>
                          <p className="text-xs text-muted-foreground line-clamp-2">
                            {notification.message}
                          </p>
                          <p className="text-xs text-muted-foreground">
                            {formatDistance(new Date(notification.created_at).getTime() / 1000)}
                          </p>
                        </div>
                        {!notification.read && (
                          <span className="h-2 w-2 rounded-full bg-primary mt-1.5 shrink-0" />
                        )}
                      </div>
                    </Link>
                  ))
                )}
              </div>
            )}
          </ScrollArea>
        </div>
      )}
    </div>
  )
}

export { NotificationPanel }
