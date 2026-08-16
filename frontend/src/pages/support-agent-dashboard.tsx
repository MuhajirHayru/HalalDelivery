import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Badge } from '@/components/ui/badge'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import { HeadphonesIcon, Search, ArrowLeft, CheckCircle2, XCircle } from 'lucide-react'

interface Ticket {
  id: number
  user: number
  user_name: string
  user_email: string
  assigned_to: number | null
  assigned_name: string | null
  subject: string
  category: string
  status: string
  priority: string
  created_at: string
  updated_at: string
  message: string
  messages: TicketMessage[]
}

interface TicketMessage {
  id: number
  sender_name: string
  sender_role: string
  body: string
  created_at: string
}

function unwrapList(data: unknown): any[] {
  if (Array.isArray(data)) return data
  if (data && typeof data === 'object' && Array.isArray((data as any).results)) return (data as any).results
  return []
}

const TICKET_STATUSES = ['OPEN', 'IN_PROGRESS', 'WAITING_ON_CUSTOMER', 'RESOLVED', 'CLOSED']
const TICKET_PRIORITIES = ['LOW', 'MEDIUM', 'HIGH', 'URGENT']

function SupportAgentDashboard() {
  const { toast } = useToast()
  const queryClient = useQueryClient()
  const [statusFilter, setStatusFilter] = useState('')
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedTicket, setSelectedTicket] = useState<Ticket | null>(null)
  const [replyBody, setReplyBody] = useState('')

  const { data: tickets, isLoading: ticketsLoading } = useQuery({
    queryKey: ['support-agent-tickets', statusFilter],
    queryFn: async () => {
      const response = await api.get('/support/tickets/', {
        params: statusFilter ? { status: statusFilter } : {},
      })
      return unwrapList(response.data) as Ticket[]
    },
  })

  const { data: agents, isLoading: agentsLoading } = useQuery({
    queryKey: ['support-agents'],
    queryFn: async () => {
      const response = await api.get('/support/tickets/agents/')
      return response.data as any[]
    },
  })

  const updateTicketMutation = useMutation({
    mutationFn: async ({ id, data }: { id: number; data: Record<string, any> }) => {
      const response = await api.patch(`/support/tickets/${id}/`, data)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['support-agent-tickets'] })
      if (selectedTicket) {
        const updated = queryClient.getQueryData<Ticket[]>(['support-agent-tickets', statusFilter])
        const next = updated?.find((t) => t.id === selectedTicket.id)
        if (next) setSelectedTicket(next)
      }
    },
    onError: (err: any) => {
      const msg = err.response?.data?.detail || 'Failed to update ticket'
      toast.error(typeof msg === 'string' ? msg : 'Failed to update ticket')
    },
  })

  const assignMutation = useMutation({
    mutationFn: async ({ id, assigned_to }: { id: number; assigned_to: number }) => {
      const response = await api.post(`/support/tickets/${id}/assign/`, { assigned_to })
      return response.data
    },
    onSuccess: () => {
      toast.success('Ticket assigned')
      queryClient.invalidateQueries({ queryKey: ['support-agent-tickets'] })
    },
    onError: (err: any) => {
      const msg = err.response?.data?.error || 'Failed to assign ticket'
      toast.error(msg)
    },
  })

  const replyMutation = useMutation({
    mutationFn: async ({ ticketId, body }: { ticketId: number; body: string }) => {
      const response = await api.post(`/support/tickets/${ticketId}/messages/`, { body })
      return response.data
    },
    onSuccess: () => {
      setReplyBody('')
      queryClient.invalidateQueries({ queryKey: ['support-agent-tickets'] })
    },
    onError: (err: any) => {
      const msg = err.response?.data?.error || 'Failed to send reply'
      toast.error(msg)
    },
  })

  const filteredTickets = tickets?.filter((t) =>
    t.subject.toLowerCase().includes(searchQuery.toLowerCase()) ||
    t.user_email?.toLowerCase().includes(searchQuery.toLowerCase())
  ) || []

  const renderStatusBadge = (status: string) => {
    const s = (status || '').toLowerCase()
    const variant = s === 'open' || s === 'in_progress' ? 'default' : 'secondary'
    return <Badge variant={variant as any}>{s.replace(/_/g, ' ')}</Badge>
  }

  const renderPriorityBadge = (priority: string) => {
    const p = (priority || '').toLowerCase()
    const variant = p === 'high' || p === 'urgent' ? 'destructive' : 'outline'
    return <Badge variant={variant as any}>{p}</Badge>
  }

  const stats = {
    open: tickets?.filter((t) => t.status === 'OPEN').length ?? 0,
    inProgress: tickets?.filter((t) => t.status === 'IN_PROGRESS' || t.status === 'WAITING_ON_CUSTOMER').length ?? 0,
    resolved: tickets?.filter((t) => t.status === 'RESOLVED' || t.status === 'CLOSED').length ?? 0,
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex items-center gap-3 mb-8">
        <HeadphonesIcon className="h-8 w-8 text-primary" />
        <div>
          <h1 className="text-3xl font-bold">Support Dashboard</h1>
          <p className="text-muted-foreground">Manage customer tickets and assign agents</p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
        <Card>
          <CardHeader className="pb-2"><CardTitle className="text-sm text-muted-foreground">Open</CardTitle></CardHeader>
          <CardContent className="text-3xl font-bold">{stats.open}</CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2"><CardTitle className="text-sm text-muted-foreground">In Progress</CardTitle></CardHeader>
          <CardContent className="text-3xl font-bold">{stats.inProgress}</CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2"><CardTitle className="text-sm text-muted-foreground">Resolved / Closed</CardTitle></CardHeader>
          <CardContent className="text-3xl font-bold">{stats.resolved}</CardContent>
        </Card>
      </div>

      <Tabs value={selectedTicket ? 'detail' : 'list'} onValueChange={(v) => v !== 'detail' && setSelectedTicket(null)} className="space-y-6">
        <TabsList>
          <TabsTrigger value="list">Tickets</TabsTrigger>
          <TabsTrigger value="detail" className={selectedTicket ? '' : 'hidden'}>Detail</TabsTrigger>
        </TabsList>

        <TabsContent value="list">
          <Card>
            <CardHeader>
              <div className="flex flex-col sm:flex-row sm:items-center gap-3">
                <div className="relative flex-1">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                  <Input
                    placeholder="Search by subject or customer email..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="pl-9"
                  />
                </div>
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="h-10 rounded-md border border-input bg-transparent px-3 py-2 text-sm"
                >
                  <option value="">All Statuses</option>
                  {TICKET_STATUSES.map((s) => (
                    <option key={s} value={s}>{s.replace(/_/g, ' ')}</option>
                  ))}
                </select>
              </div>
            </CardHeader>
            <CardContent>
              {ticketsLoading ? (
                <div className="space-y-4">Loading...</div>
              ) : (
                <ScrollArea className="h-[32rem]">
                  <div className="space-y-3">
                    {filteredTickets.length === 0 && <p className="text-muted-foreground">No tickets found.</p>}
                    {filteredTickets.map((ticket) => (
                      <button
                        key={ticket.id}
                        onClick={() => setSelectedTicket(ticket)}
                        className="w-full text-left p-4 rounded-xl border border-border hover:bg-accent transition-colors"
                      >
                        <div className="flex items-center justify-between gap-3">
                          <div className="min-w-0">
                            <p className="font-medium truncate">{ticket.subject}</p>
                            <p className="text-sm text-muted-foreground truncate">
                              {ticket.user_name || ticket.user_email} · {ticket.category}
                            </p>
                            <p className="text-xs text-muted-foreground mt-0.5">
                              #{ticket.id} · {new Date(ticket.created_at).toLocaleDateString()}
                              {ticket.assigned_name ? ` · Assigned: ${ticket.assigned_name}` : ' · Unassigned'}
                            </p>
                          </div>
                          <div className="flex gap-2 shrink-0">
                            {renderPriorityBadge(ticket.priority)}
                            {renderStatusBadge(ticket.status)}
                          </div>
                        </div>
                      </button>
                    ))}
                  </div>
                </ScrollArea>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="detail">
          {selectedTicket && (
            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <div className="flex items-center justify-between flex-wrap gap-2">
                    <Button variant="ghost" size="sm" onClick={() => setSelectedTicket(null)}>
                      <ArrowLeft className="h-4 w-4 mr-2" />Back to tickets
                    </Button>
                    <div className="flex gap-2">
                      {renderPriorityBadge(selectedTicket.priority)}
                      {renderStatusBadge(selectedTicket.status)}
                    </div>
                  </div>
                  <CardTitle className="mt-2">#{selectedTicket.id} {selectedTicket.subject}</CardTitle>
                  <div className="text-sm text-muted-foreground space-y-0.5">
                    <p>Customer: {selectedTicket.user_name || selectedTicket.user_email} ({selectedTicket.user_email})</p>
                    <p>Category: {selectedTicket.category} · Created: {new Date(selectedTicket.created_at).toLocaleString()}</p>
                    {selectedTicket.assigned_name && <p>Assigned to: {selectedTicket.assigned_name}</p>}
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Status</label>
                      <div className="flex flex-wrap gap-2">
                        {TICKET_STATUSES.map((s) => (
                          <Button
                            key={s}
                            size="sm"
                            variant={selectedTicket.status === s ? 'default' : 'outline'}
                            onClick={() => updateTicketMutation.mutate({ id: selectedTicket.id, data: { status: s } })}
                            disabled={updateTicketMutation.isPending}
                          >
                            {s === 'RESOLVED' || s === 'CLOSED' ? <CheckCircle2 className="h-4 w-4 mr-1" /> : null}
                            {s.replace(/_/g, ' ')}
                          </Button>
                        ))}
                      </div>
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Priority</label>
                      <div className="flex flex-wrap gap-2">
                        {TICKET_PRIORITIES.map((p) => (
                          <Button
                            key={p}
                            size="sm"
                            variant={selectedTicket.priority === p ? 'default' : 'outline'}
                            onClick={() => updateTicketMutation.mutate({ id: selectedTicket.id, data: { priority: p } })}
                            disabled={updateTicketMutation.isPending}
                          >
                            {p}
                          </Button>
                        ))}
                      </div>
                    </div>
                  </div>
                  <div className="mt-4 space-y-2">
                    <label className="text-sm font-medium">Assign to agent</label>
                    <div className="flex flex-col sm:flex-row sm:items-center gap-2">
                      <select
                        className="flex-1 h-10 rounded-md border border-input bg-transparent px-3 py-2 text-sm"
                        value={selectedTicket.assigned_to ?? ''}
                        onChange={(e) => {
                          const id = Number(e.target.value)
                          if (id) assignMutation.mutate({ id: selectedTicket.id, assigned_to: id })
                        }}
                        disabled={assignMutation.isPending || agentsLoading}
                      >
                        <option value="">Unassigned</option>
                        {agents?.map((a) => (
                          <option key={a.id} value={a.id}>{a.full_name || a.email}</option>
                        ))}
                      </select>
                      {selectedTicket.assigned_to && (
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => updateTicketMutation.mutate({ id: selectedTicket.id, data: { assigned_to: null } })}
                        >
                          <XCircle className="h-4 w-4 mr-1" />Unassign
                        </Button>
                      )}
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Conversation</CardTitle>
                </CardHeader>
                <CardContent>
                  {selectedTicket.message && (
                    <div className="p-4 rounded-xl border border-border mb-4">
                      <p className="text-sm whitespace-pre-wrap">{selectedTicket.message}</p>
                      <p className="text-xs text-muted-foreground mt-2">
                        {selectedTicket.user_name || selectedTicket.user_email} · {new Date(selectedTicket.created_at).toLocaleString()}
                      </p>
                    </div>
                  )}
                  <div className="space-y-3 mb-4">
                    {selectedTicket.messages?.map((m) => (
                      <div key={m.id} className="p-4 rounded-xl border border-border">
                        <div className="flex items-center justify-between mb-1">
                          <p className="text-sm font-medium">{m.sender_name || m.sender_role}</p>
                          <p className="text-xs text-muted-foreground">{new Date(m.created_at).toLocaleString()}</p>
                        </div>
                        <p className="text-sm whitespace-pre-wrap">{m.body}</p>
                      </div>
                    ))}
                  </div>
                  <div className="space-y-2">
                    <Textarea value={replyBody} onChange={(e) => setReplyBody(e.target.value)} placeholder="Write a reply..." rows={3} />
                    <Button
                      onClick={() => replyMutation.mutate({ ticketId: selectedTicket.id, body: replyBody })}
                      disabled={!replyBody}
                    >
                      Send Reply
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </TabsContent>
      </Tabs>
    </div>
  )
}

export default SupportAgentDashboard
