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
import { MessageSquare, Plus, Search, ArrowLeft } from 'lucide-react'

interface Ticket {
  id: number
  subject: string
  status: string
  priority: string
  category: string
  created_at: string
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

interface FAQ {
  id: number
  question: string
  answer: string
  category: string
}

function unwrapList(data: unknown): any[] {
  if (Array.isArray(data)) return data
  if (data && typeof data === 'object' && Array.isArray((data as any).results)) return (data as any).results
  return []
}

function SupportPage() {
  const { toast } = useToast()
  const queryClient = useQueryClient()
  const [activeTab, setActiveTab] = useState('faq')
  const [subject, setSubject] = useState('')
  const [message, setMessage] = useState('')
  const [category, setCategory] = useState('OTHER')
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedTicket, setSelectedTicket] = useState<Ticket | null>(null)
  const [replyBody, setReplyBody] = useState('')

  const { data: tickets, isLoading: ticketsLoading } = useQuery({
    queryKey: ['tickets'],
    queryFn: async () => {
      const response = await api.get('/support/tickets/')
      return unwrapList(response.data) as Ticket[]
    },
  })

  const { data: faqs, isLoading: faqsLoading } = useQuery({
    queryKey: ['faqs'],
    queryFn: async () => {
      const response = await api.get('/support/faqs/')
      return unwrapList(response.data) as FAQ[]
    },
  })

  const createTicketMutation = useMutation({
    mutationFn: async (data: { subject: string; message: string; category: string }) => {
      const response = await api.post('/support/tickets/', data)
      return response.data
    },
    onSuccess: () => {
      toast.success('Ticket created successfully')
      setSubject('')
      setMessage('')
      queryClient.invalidateQueries({ queryKey: ['tickets'] })
      setActiveTab('tickets')
    },
  })

  const replyMutation = useMutation({
    mutationFn: async ({ ticketId, body }: { ticketId: number; body: string }) => {
      const response = await api.post(`/support/tickets/${ticketId}/messages/`, { body })
      return response.data
    },
    onSuccess: () => {
      setReplyBody('')
      queryClient.invalidateQueries({ queryKey: ['tickets'] })
      queryClient.invalidateQueries({ queryKey: ['ticket', selectedTicket?.id] })
    },
  })

  const filteredFaqs = faqs?.filter((faq) =>
    faq.question.toLowerCase().includes(searchQuery.toLowerCase()) ||
    faq.answer.toLowerCase().includes(searchQuery.toLowerCase())
  ) || []

  const renderStatusBadge = (status: string) => {
    const s = (status || '').toLowerCase()
    const variant = s === 'open' || s === 'in_progress' ? 'default' : 'secondary'
    return <Badge variant={variant as any}>{s.replace(/_/g, ' ')}</Badge>
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="flex items-center gap-3 mb-8">
        <MessageSquare className="h-8 w-8 text-primary" />
        <div>
          <h1 className="text-3xl font-bold">Support</h1>
          <p className="text-muted-foreground">How can we help you today?</p>
        </div>
      </div>

      <Tabs value={selectedTicket ? 'detail' : activeTab} onValueChange={(v) => v !== 'detail' && setActiveTab(v)} className="space-y-6">
        <TabsList className={selectedTicket ? 'hidden' : ''}>
          <TabsTrigger value="faq">FAQ</TabsTrigger>
          <TabsTrigger value="tickets">My Tickets</TabsTrigger>
          <TabsTrigger value="contact">Contact Us</TabsTrigger>
        </TabsList>

        <TabsContent value="faq">
          <Card>
            <CardHeader>
              <div className="relative flex-1">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <Input
                  placeholder="Search FAQs..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-9"
                />
              </div>
            </CardHeader>
            <CardContent>
              {faqsLoading ? (
                <div className="space-y-4">Loading...</div>
              ) : (
                <ScrollArea className="h-96">
                  <div className="space-y-2">
                    {filteredFaqs.length === 0 && <p className="text-muted-foreground">No FAQs found.</p>}
                    {filteredFaqs.map((faq) => (
                      <div key={faq.id} className="p-4 rounded-xl border border-border hover:bg-accent transition-colors">
                        <h3 className="font-medium mb-1">{faq.question}</h3>
                        <p className="text-sm text-muted-foreground">{faq.answer}</p>
                        {faq.category && <Badge variant="outline" className="mt-2 text-xs">{faq.category}</Badge>}
                      </div>
                    ))}
                  </div>
                </ScrollArea>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="tickets">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle>My Tickets</CardTitle>
              <Button size="sm" onClick={() => setActiveTab('contact')}>
                <Plus className="h-4 w-4 mr-2" />New Ticket
              </Button>
            </CardHeader>
            <CardContent>
              {ticketsLoading ? (
                <div className="space-y-4">Loading...</div>
              ) : (
                <ScrollArea className="h-96">
                  <div className="space-y-3">
                    {tickets?.length === 0 && <p className="text-muted-foreground">No tickets yet. Create one from the Contact Us tab.</p>}
                    {tickets?.map((ticket) => (
                      <button
                        key={ticket.id}
                        onClick={() => setSelectedTicket(ticket)}
                        className="w-full text-left p-4 rounded-xl border border-border hover:bg-accent transition-colors"
                      >
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="font-medium">{ticket.subject}</p>
                            <p className="text-sm text-muted-foreground">
                              {new Date(ticket.created_at).toLocaleDateString()}
                            </p>
                          </div>
                          <div className="flex gap-2">
                            {renderStatusBadge(ticket.status)}
                            <Badge variant="outline">{ticket.priority}</Badge>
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

        <TabsContent value="contact">
          <Card>
            <CardHeader>
              <CardTitle>Create a Ticket</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4 max-w-xl">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Category</label>
                  <select
                    value={category}
                    onChange={(e) => setCategory(e.target.value)}
                    className="w-full h-10 rounded-md border border-input bg-transparent px-3 py-2 text-sm"
                  >
                    <option value="ORDER">Order</option>
                    <option value="PAYMENT">Payment</option>
                    <option value="DELIVERY">Delivery</option>
                    <option value="RESTAURANT">Restaurant</option>
                    <option value="ACCOUNT">Account</option>
                    <option value="OTHER">Other</option>
                  </select>
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Subject</label>
                  <Input value={subject} onChange={(e) => setSubject(e.target.value)} placeholder="Brief description of your issue" />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Message</label>
                  <Textarea value={message} onChange={(e) => setMessage(e.target.value)} placeholder="Describe your issue in detail" rows={5} />
                </div>
                <Button onClick={() => createTicketMutation.mutate({ subject, message, category })} disabled={!subject || !message}>
                  Submit Ticket
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="detail">
          {selectedTicket && (
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <Button variant="ghost" size="sm" onClick={() => setSelectedTicket(null)}>
                    <ArrowLeft className="h-4 w-4 mr-2" />Back to tickets
                  </Button>
                  <div className="flex gap-2">
                    {renderStatusBadge(selectedTicket.status)}
                    <Badge variant="outline">{selectedTicket.priority}</Badge>
                  </div>
                </div>
                <CardTitle className="mt-2">{selectedTicket.subject}</CardTitle>
              </CardHeader>
              <CardContent>
                {selectedTicket.message && (
                  <div className="p-4 rounded-xl border border-border mb-4">
                    <p className="text-sm whitespace-pre-wrap">{selectedTicket.message}</p>
                    <p className="text-xs text-muted-foreground mt-2">{new Date(selectedTicket.created_at).toLocaleString()}</p>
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
                  <Button onClick={() => replyMutation.mutate({ ticketId: selectedTicket.id, body: replyBody })} disabled={!replyBody}>
                    Send Reply
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>
      </Tabs>
    </div>
  )
}

export default SupportPage
