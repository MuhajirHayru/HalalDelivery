import { useState, useRef, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { ScrollArea } from '@/components/ui/scroll-area'
import { cn } from '@/lib/utils'
import { Bot, Send, X, MessageCircle, HelpCircle, ShoppingCart, MapPin, CreditCard, Clock } from 'lucide-react'

interface Message {
  id: number
  text: string
  isBot: boolean
  timestamp: Date
}

interface QuickAction {
  label: string
  icon: React.ReactNode
  question: string
}

const quickActions: QuickAction[] = [
  { label: 'How to order?', icon: <ShoppingCart className="h-4 w-4" />, question: 'How do I place an order?' },
  { label: 'Track order', icon: <MapPin className="h-4 w-4" />, question: 'How do I track my order?' },
  { label: 'Payment', icon: <CreditCard className="h-4 w-4" />, question: 'What payment methods are accepted?' },
  { label: 'Delivery time', icon: <Clock className="h-4 w-4" />, question: 'How long does delivery take?' },
]

const knowledgeBase: Record<string, string> = {
  'how do i place an order': 'To place an order:\n1. Browse restaurants from the "Browse" page\n2. Select a restaurant you like\n3. Add items to your cart using the + button\n4. Go to your cart and click "Checkout"\n5. Select your delivery address and payment method\n6. Click "Pay" to place your order!',
  'how do i track my order': 'To track your order:\n1. Go to "Orders" from the sidebar\n2. Click on any active order\n3. You\'ll see a real-time map showing your rider\'s location\n4. The order timeline shows each step: Confirmed → Preparing → Ready → Picked Up → Delivered',
  'what payment methods are accepted': 'We accept multiple payment methods:\n• Credit/Debit Cards (Visa, Mastercard)\n• Mobile Money (Telebirr, CBE Birr)\n• Digital Wallets\n• Cash on Delivery\n\nYou can select your preferred method at checkout.',
  'how long does delivery take': 'Standard delivery takes 30-45 minutes. For faster delivery, select "Express" at checkout for 15-20 minute delivery (additional express fee). Orders over the free delivery threshold get free standard delivery!',
  'what is halal delivery': 'HalalDelivery is a premium halal food delivery platform. Every restaurant on our platform is verified for halal compliance. We connect you with authentic halal restaurants near you in Addis Ababa.',
  'how do i become a restaurant partner': 'To become a restaurant partner:\n1. Visit our website\n2. Click "Partner with Us"\n3. Fill out the application form\n4. Our team will review within 48 hours\n5. Once approved, you\'ll get access to the restaurant dashboard',
  'can i schedule an order': 'Yes! You can schedule orders up to 7 days in advance. During checkout, select your preferred delivery time instead of ordering for immediate delivery.',
  'what is the refund policy': 'If you have issues with your order:\n1. Go to the order details\n2. Click "Report Issue"\n3. Submit within 24 hours of delivery\n4. We\'ll review and process refunds within 48 hours',
  'how do i change my delivery address': 'To change your delivery address:\n1. Go to Profile from the sidebar\n2. Scroll to "Saved Addresses"\n3. Click "Edit" to modify or add new addresses\n4. You can set a default address for faster checkout',
  'how do i contact support': 'You can contact support through:\n1. The "Support" page in the sidebar\n2. Chat with restaurants directly from the "Chat" page\n3. Create a ticket for specific issues\nOur support team responds within 24 hours.',
  'how do i write a review': 'To write a review:\n1. Go to "Reviews" from the sidebar\n2. Select "Write a Review" tab\n3. Choose the restaurant\n4. Rate your experience (1-5 stars)\n5. Write your review and submit',
  'how does the wallet work': 'Your wallet lets you:\n• Store money for quick payments\n• Top up using cards or mobile money\n• Earn rewards on transactions\n• View your spending history\n\nGo to "Wallet" from the sidebar to manage your balance.',
  'what are loyalty points': 'You earn loyalty points with every order! Points can be redeemed for discounts on future orders. Check your wallet to see your current rewards balance.',
  'hello': 'Hello! Welcome to HalalDelivery. I\'m your AI assistant. I can help you with:\n• How to use the app\n• Order tracking\n• Payment methods\n• Account settings\n• And more!\n\nWhat would you like to know?',
  'hi': 'Hi there! How can I help you today? You can ask me about ordering, payments, delivery, or anything else about HalalDelivery!',
  'help': 'I\'m here to help! You can ask me about:\n\n• How to place orders\n• Tracking your delivery\n• Payment methods\n• Restaurant partnerships\n• Account settings\n• Refunds and support\n\nJust type your question or tap one of the quick actions below!',
  'thank you': 'You\'re welcome! Is there anything else I can help you with? Feel free to ask anytime!',
  'thanks': 'Happy to help! Let me know if you have any other questions about HalalDelivery.',
}

function getResponse(input: string): string {
  const lower = input.toLowerCase().trim()

  for (const [key, value] of Object.entries(knowledgeBase)) {
    if (lower.includes(key) || key.includes(lower)) {
      return value
    }
  }

  if (lower.includes('order') || lower.includes('food') || lower.includes('restaurant')) {
    return 'For ordering food, go to the "Browse" page to see restaurants near you. Select a restaurant, add items to your cart, and proceed to checkout. Would you like more details about any specific step?'
  }

  if (lower.includes('deliver') || lower.includes('rider')) {
    return 'Our delivery riders typically deliver within 30-45 minutes. You can track your order in real-time from the "Orders" page. Express delivery (15-20 min) is available for an additional fee.'
  }

  if (lower.includes('account') || lower.includes('profile') || lower.includes('password')) {
    return 'To manage your account:\n• Go to "Profile" to update your name, phone, and addresses\n• Go to "Settings" to change language and notification preferences\n\nNeed help with something specific?'
  }

  if (lower.includes('cancel')) {
    return 'To cancel an order, go to "Orders" and click on your active order. If the order is still being prepared, you can cancel it. Once picked up by a rider, cancellation may not be possible.'
  }

  return 'I\'m not sure I understand that question. Could you rephrase it? Here are some topics I can help with:\n\n• How to order food\n• Tracking orders\n• Payment methods\n• Account settings\n• Delivery information\n• Restaurant partnerships'
}

function AIAssistant() {
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 1,
      text: 'Hello! I\'m your HalalDelivery assistant. How can I help you today?',
      isBot: true,
      timestamp: new Date(),
    },
  ])
  const [input, setInput] = useState('')
  const scrollRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [messages])

  const sendMessage = (text: string) => {
    if (!text.trim()) return

    const userMessage: Message = {
      id: Date.now(),
      text: text.trim(),
      isBot: false,
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])
    setInput('')

    setTimeout(() => {
      const response = getResponse(text)
      const botMessage: Message = {
        id: Date.now() + 1,
        text: response,
        isBot: true,
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, botMessage])
    }, 500)
  }

  return (
    <>
      {!isOpen && (
        <Button
          onClick={() => setIsOpen(true)}
          className="fixed bottom-6 right-6 z-50 h-14 w-14 rounded-full shadow-lg gap-2"
          size="icon"
        >
          <MessageCircle className="h-6 w-6" />
        </Button>
      )}

      {isOpen && (
        <div className="fixed bottom-6 right-6 z-50 w-[380px] h-[520px] bg-card border border-border rounded-2xl shadow-2xl flex flex-col overflow-hidden">
          <div className="flex items-center justify-between p-4 border-b border-border bg-primary text-primary-foreground">
            <div className="flex items-center gap-2">
              <Bot className="h-5 w-5" />
              <div>
                <h3 className="font-semibold text-sm">AI Assistant</h3>
                <p className="text-xs opacity-80">HalalDelivery Help</p>
              </div>
            </div>
            <Button
              variant="ghost"
              size="icon"
              className="h-8 w-8 text-primary-foreground hover:bg-primary-foreground/20"
              onClick={() => setIsOpen(false)}
            >
              <X className="h-4 w-4" />
            </Button>
          </div>

          <div className="flex-1 overflow-hidden">
            <ScrollArea className="h-full p-4">
              <div className="space-y-4" ref={scrollRef}>
                {messages.map((msg) => (
                  <div
                    key={msg.id}
                    className={cn('flex', msg.isBot ? 'justify-start' : 'justify-end')}
                  >
                    <div
                      className={cn(
                        'max-w-[85%] rounded-2xl px-4 py-2.5 text-sm whitespace-pre-line',
                        msg.isBot
                          ? 'bg-muted text-foreground rounded-bl-none'
                          : 'bg-primary text-primary-foreground rounded-br-none'
                      )}
                    >
                      {msg.text}
                    </div>
                  </div>
                ))}
              </div>
            </ScrollArea>
          </div>

          {messages.length <= 2 && (
            <div className="px-4 pb-2">
              <p className="text-xs text-muted-foreground mb-2 flex items-center gap-1">
                <HelpCircle className="h-3 w-3" />
                Quick questions
              </p>
              <div className="flex flex-wrap gap-1.5">
                {quickActions.map((action) => (
                  <Button
                    key={action.label}
                    variant="outline"
                    size="sm"
                    className="h-7 text-xs gap-1 rounded-full"
                    onClick={() => sendMessage(action.question)}
                  >
                    {action.icon}
                    {action.label}
                  </Button>
                ))}
              </div>
            </div>
          )}

          <div className="p-3 border-t border-border">
            <form
              onSubmit={(e) => {
                e.preventDefault()
                sendMessage(input)
              }}
              className="flex items-center gap-2"
            >
              <Input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask me anything..."
                className="flex-1"
              />
              <Button type="submit" size="icon" className="h-9 w-9 shrink-0" disabled={!input.trim()}>
                <Send className="h-4 w-4" />
              </Button>
            </form>
          </div>
        </div>
      )}
    </>
  )
}

export { AIAssistant }
