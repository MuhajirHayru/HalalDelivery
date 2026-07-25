import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ScrollArea } from '@/components/ui/scroll-area'
import { api } from '@/lib/axios'
import { useTranslation } from 'react-i18next'
import { cn, formatCurrency } from '@/lib/utils'
import { Wallet, TrendingUp, ArrowUpRight, ArrowDownLeft, Plus } from 'lucide-react'

interface Transaction {
  id: number
  amount: number
  type: 'credit' | 'debit'
  description: string
  createdAt: string
  status: 'completed' | 'pending' | 'failed'
}

function WalletPage() {
  const { t } = useTranslation()
  const queryClient = useQueryClient()

  const { data: wallet, isLoading } = useQuery({
    queryKey: ['wallet'],
    queryFn: async () => {
      const response = await api.get('/wallet/')
      return response.data
    },
  })

  const { data: transactions } = useQuery({
    queryKey: ['transactions'],
    queryFn: async () => {
      const response = await api.get('/wallet/transactions/')
      return response.data.results as Transaction[]
    },
  })

  const topUpMutation = useMutation({
    mutationFn: async (amount: number) => {
      const response = await api.post('/wallet/top-up/', { amount })
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['wallet'] })
      queryClient.invalidateQueries({ queryKey: ['transactions'] })
    },
  })

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">Wallet</h1>

      <Card className="mb-8">
        <CardContent className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-muted-foreground">Available Balance</p>
              <p className="text-4xl font-bold mt-1">
                {isLoading ? '...' : formatCurrency(wallet?.balance || 0)}
              </p>
            </div>
            <Button onClick={() => topUpMutation.mutate(50)}>
              <Plus className="h-4 w-4 mr-2" />
              Top Up
            </Button>
          </div>
          <div className="grid grid-cols-3 gap-4 mt-6">
            <div className="text-center p-4 rounded-xl bg-muted/50">
              <p className="text-sm text-muted-foreground">Total Spent</p>
              <p className="font-semibold">{formatCurrency(wallet?.total_spent || 0)}</p>
            </div>
            <div className="text-center p-4 rounded-xl bg-muted/50">
              <p className="text-sm text-muted-foreground">Top Ups</p>
              <p className="font-semibold">{formatCurrency(wallet?.total_topups || 0)}</p>
            </div>
            <div className="text-center p-4 rounded-xl bg-muted/50">
              <p className="text-sm text-muted-foreground">Rewards</p>
              <p className="font-semibold">{formatCurrency(wallet?.rewards || 0)}</p>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Transaction History</CardTitle>
        </CardHeader>
        <CardContent>
          <ScrollArea className="h-96">
            <div className="space-y-3">
              {transactions?.length === 0 && (
                <p className="text-center text-muted-foreground py-8">No transactions yet</p>
              )}
              {transactions?.map((tx) => (
                <div key={tx.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                  <div className="flex items-center gap-3">
                    <div className={cn(
                      'h-10 w-10 rounded-full flex items-center justify-center',
                      tx.type === 'credit' ? 'bg-green-100 text-green-600' : 'bg-red-100 text-red-600'
                    )}>
                      {tx.type === 'credit' ? <ArrowUpRight className="h-5 w-5" /> : <ArrowDownLeft className="h-5 w-5" />}
                    </div>
                    <div>
                      <p className="font-medium text-sm">{tx.description}</p>
                      <p className="text-xs text-muted-foreground">
                        {new Date(tx.createdAt).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className={cn('font-semibold', tx.type === 'credit' ? 'text-green-600' : 'text-red-600')}>
                      {tx.type === 'credit' ? '+' : '-'}{formatCurrency(tx.amount)}
                    </p>
                    <Badge variant={tx.status === 'completed' ? 'default' : 'secondary'} className="text-xs">
                      {tx.status}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          </ScrollArea>
        </CardContent>
      </Card>
    </div>
  )
}

export default WalletPage
