import { useState, useEffect, useRef } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Avatar } from '@/components/ui/avatar'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Input } from '@/components/ui/input'
import { api } from '@/lib/axios'
import { useAuthStore } from '@/store/auth-store'
import { useTranslation } from 'react-i18next'
import { Send } from 'lucide-react'
import { timeAgo, cn } from '@/lib/utils'
import { motion, AnimatePresence } from 'framer-motion'

interface Message {
  id: number
  sender: number
  sender_email: string
  content: string
  created_at: string
}

interface ChatRoom {
  id: number
  name: string
  type: 'restaurant' | 'support'
  lastMessage: string
  unread: number
  last_message?: { content?: string; sender_email?: string } | null
}

function ChatPage() {
  const { t } = useTranslation()
  const { user } = useAuthStore()
  const [selectedChat, setSelectedChat] = useState<number | null>(null)
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const queryClient = useQueryClient()

  const { data: chatRooms, isLoading: roomsLoading } = useQuery({
    queryKey: ['chat-rooms'],
    queryFn: async () => {
      const response = await api.get('/chat/conversations/')
      return response.data.results as ChatRoom[]
    },
  })

  const { data: roomMessages } = useQuery({
    queryKey: ['chat-messages', selectedChat],
    queryFn: async () => {
      const response = await api.get(`/chat/conversations/${selectedChat}/messages/`)
      return response.data as Message[]
    },
    enabled: !!selectedChat,
  })

  const sendMutation = useMutation({
    mutationFn: async (content: string) => {
      const response = await api.post('/chat/messages/', { conversation: selectedChat, content })
      return response.data
    },
    onSuccess: (data) => {
      setMessages((prev) => [...prev, data])
      setMessage('')
      queryClient.invalidateQueries({ queryKey: ['chat-messages', selectedChat] })
    },
  })

  useEffect(() => {
    if (roomMessages) {
      setMessages(roomMessages)
    }
  }, [roomMessages])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const selectedRoom = chatRooms?.find((r) => r.id === selectedChat)
  const currentUserId = user?.id

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">{t('chat.title')}</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 h-[600px]">
        <Card className="md:col-span-1">
          <CardHeader>
            <CardTitle>{t('chat.chats')}</CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <ScrollArea className="h-[520px]">
              {roomsLoading ? (
                <div className="p-4 space-y-3">
                  {Array.from({ length: 4 }).map((_, i) => (
                    <div key={i} className="h-16 bg-muted rounded animate-pulse" />
                  ))}
                </div>
              ) : (
                <div className="divide-y divide-border">
                  {chatRooms?.map((room) => (
                    <button
                      key={room.id}
                      onClick={() => setSelectedChat(room.id)}
                      className={cn(
                        'w-full text-left p-4 hover:bg-accent transition-colors',
                        selectedChat === room.id && 'bg-accent'
                      )}
                    >
                      <div className="flex items-center gap-3">
                        <Avatar>
                          <div className="h-full w-full flex items-center justify-center bg-primary/10 text-primary">
                            {room.name.charAt(0)}
                          </div>
                        </Avatar>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center justify-between">
                            <p className="font-medium text-sm truncate">{room.name}</p>
                            {room.unread > 0 && (
                              <span className="h-5 w-5 rounded-full bg-primary text-xs text-white flex items-center justify-center">
                                {room.unread}
                              </span>
                            )}
                          </div>
                          <p className="text-xs text-muted-foreground truncate">
                            {room.last_message?.content || room.lastMessage}
                          </p>
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              )}
            </ScrollArea>
          </CardContent>
        </Card>

        <Card className="md:col-span-2 flex flex-col">
          {selectedRoom ? (
            <>
              <CardHeader className="border-b border-border">
                <div className="flex items-center gap-3">
                  <Avatar>
                    <div className="h-full w-full flex items-center justify-center bg-primary/10 text-primary">
                      {selectedRoom.name.charAt(0)}
                    </div>
                  </Avatar>
                  <div>
                    <CardTitle className="text-base">{selectedRoom.name}</CardTitle>
                    <p className="text-xs text-green-600">{t('chat.online')}</p>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="flex-1 p-0">
                <ScrollArea className="h-[400px] p-4">
                  <div className="space-y-4">
                    <AnimatePresence>
                      {messages.map((msg) => {
                        const isSelf = currentUserId && msg.sender === Number(currentUserId)
                        return (
                          <motion.div
                            key={msg.id}
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            className={`flex ${isSelf ? 'justify-end' : 'justify-start'}`}
                          >
                            <div className={`max-w-[70%] rounded-2xl px-4 py-2 ${
                              isSelf
                                ? 'bg-primary text-primary-foreground rounded-br-none'
                                : 'bg-muted rounded-bl-none'
                            }`}>
                              <p className="text-sm">{msg.content}</p>
                              <p className={`text-xs mt-1 ${
                                isSelf ? 'text-primary-foreground/70' : 'text-muted-foreground'
                              }`}>
                                {timeAgo(msg.created_at)}
                              </p>
                            </div>
                          </motion.div>
                        )
                      })}
                    </AnimatePresence>
                    <div ref={messagesEndRef} />
                  </div>
                </ScrollArea>
              </CardContent>
              <div className="p-4 border-t border-border">
                <form
                  onSubmit={(e) => {
                    e.preventDefault()
                    if (message.trim()) sendMutation.mutate(message)
                  }}
                  className="flex items-center gap-2"
                >
                  <Input
                    value={message}
                    onChange={(e) => setMessage(e.target.value)}
                    placeholder={t('chat.typeMessage')}
                    className="flex-1"
                  />
                  <Button type="submit" size="icon" disabled={!message.trim()}>
                    <Send className="h-4 w-4" />
                  </Button>
                </form>
              </div>
            </>
          ) : (
            <div className="flex-1 flex items-center justify-center text-muted-foreground">
              {t('chat.selectChat')}
            </div>
          )}
        </Card>
      </div>
    </div>
  )
}

export default ChatPage
