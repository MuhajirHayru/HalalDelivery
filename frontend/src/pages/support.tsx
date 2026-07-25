import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Label } from '@/components/ui/label'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Badge } from '@/components/ui/badge'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import { MessageSquare, Plus, Search } from 'lucide-react'
import { motion } from 'framer-motion'

interface Ticket {
  id: number
  subject: string
  status: 'open' | 'in_progress' | 'resolved' | 'closed'
  priority: 'low' | 'medium' | 'high'
  createdAt: string
}

interface FAQ {
  id: number
  question: string
  answer: string
  category: string
}

function SupportPage() {
  const { toast } = useToast()
  const queryClient = useQueryClient()
  const [subject, setSubject] = useState('')
  const [message, setMessage] = useState('')
  const [searchQuery, setSearchQuery] = useState('')

  const { data: tickets, isLoading: ticketsLoading } = useQuery({
    queryKey: ['tickets'],
    queryFn: async () => {
      const response = await api.get('/support/tickets/')
      return response.data.results as Ticket[]
    },
  })

  const { data: faqs, isLoading: faqsLoading } = useQuery({
    queryKey: ['faqs'],
    queryFn: async () => {
      const response = await api.get('/support/faqs/')
      return response.data.results as FAQ[]
    },
  })

  const createTicketMutation = useMutation({
    mutationFn: async (data: { subject: string; message: string }) => {
      const response = await api.post('/support/tickets/', data)
      return response.data
    },
    onSuccess: () => {
      toast.success('Ticket created successfully')
      setSubject('')
      setMessage('')
      queryClient.invalidateQueries({ queryKey: ['tickets'] })
    },
  })

  const filteredFaqs = faqs?.filter((faq) =>
    faq.question.toLowerCase().includes(searchQuery.toLowerCase()) ||
    faq.answer.toLowerCase().includes(searchQuery.toLowerCase())
  ) || []

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="flex items-center gap-3 mb-8">
        <MessageSquare className="h-8 w-8 text-primary" />
        <div>
          <h1 className="text-3xl font-bold">Support</h1>
          <p className="text-muted-foreground">How can we help you today?</p>
        </div>
      </div>

      <Tabs defaultValue="faq" className="space-y-6">
        <TabsList>
          <TabsTrigger value="faq">FAQ</TabsTrigger>
          <TabsTrigger value="tickets">My Tickets</TabsTrigger>
          <TabsTrigger value="contact">Contact Us</TabsTrigger>
        </TabsList>

        <TabsContent value="faq">
          <Card>
            <CardHeader>
              <div className="flex items-center gap-4">
                <div className="relative flex-1">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                  <Input
                    placeholder="Search FAQs..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="pl-9"
                  />
                </div>
              </div>
            </CardHeader>
            <CardContent>
              {faqsLoading ? (
                <div className="space-y-4">Loading...</div>
              ) : (
                <ScrollArea className="h-96">
                  <div className="space-y-2">
                    {filteredFaqs.map((faq) => (
                      <div key={faq.id} className="p-4 rounded-xl border border-border hover:bg-accent transition-colors">
                        <h3 className="font-medium mb-1">{faq.question}</h3>
                        <p className="text-sm text-muted-foreground">{faq.answer}</p>
                        <Badge variant="outline" className="mt-2 text-xs">{faq.category}</Badge>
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
              <Button size="sm"><Plus className="h-4 w-4 mr-2" />New Ticket</Button>
            </CardHeader>
            <CardContent>
              {ticketsLoading ? (
                <div className="space-y-4">Loading...</div>
              ) : (
                <ScrollArea className="h-96">
                  <div className="space-y-3">
                    {tickets?.map((ticket) => (
                      <div key={ticket.id} className="p-4 rounded-xl border border-border hover:bg-accent transition-colors">
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="font-medium">{ticket.subject}</p>
                            <p className="text-sm text-muted-foreground">
                              {new Date(ticket.createdAt).toLocaleDateString()}
                            </p>
                          </div>
                          <div className="flex gap-2">
                            <Badge variant={ticket.status === 'open' ? 'default' : 'secondary'}>
                              {ticket.status.replace('_', ' ')}
                            </Badge>
                            <Badge variant="outline">{ticket.priority}</Badge>
                          </div>
                        </div>
                      </div>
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
                  <label className="text-sm font-medium">Subject</label>
                  <Input value={subject} onChange={(e) => setSubject(e.target.value)} placeholder="Brief description of your issue" />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Message</label>
                  <Textarea value={message} onChange={(e) => setMessage(e.target.value)} placeholder="Describe your issue in detail" rows={5} />
                </div>
                <Button onClick={() => createTicketMutation.mutate({ subject, message })} disabled={!subject || !message}>
                  Submit Ticket
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}

export default SupportPage
