import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { ScrollArea } from '@/components/ui/scroll-area'
import { api } from '@/lib/axios'
import { useTranslation } from 'react-i18next'
import { usePlatformConfig } from '@/hooks/use-platform-config'
import { cn, formatCurrency } from '@/lib/utils'
import { ArrowUpRight, ArrowDownLeft, Plus, Smartphone } from 'lucide-react'

interface Transaction {
  id: number
  amount: number
  type: 'credit' | 'debit'
  description: string
  created_at: string
  status: string
}

function WalletPage() {
  const { t } = useTranslation()
  const { config } = usePlatformConfig()
  const [topUpAmount, setTopUpAmount] = useState('')
  const [showTopUp, setShowTopUp] = useState(false)

  const { data: wallet, isLoading } = useQuery({
    queryKey: ['wallet'],
    queryFn: async () => {
      const response = await api.get('/wallets/')
      return response.data.results?.[0]
    },
  })

  const { data: transactions } = useQuery({
    queryKey: ['transactions'],
    queryFn: async () => {
      const response = await api.get('/wallets/transactions/')
      return (response.data.results as Transaction[]) ?? []
    },
  })

  const topUpMutation = useMutation({
    mutationFn: async (amount: number) => {
      const response = await api.post('/payments/chapa/initialize/', {
        amount,
        currency: config.currency,
      })
      return response.data
    },
    onSuccess: (data) => {
      if (data.checkout_url) {
        window.location.href = data.checkout_url
      }
    },
  })

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">{t('wallet.title')}</h1>

      <Card className="mb-8">
        <CardContent className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-muted-foreground">{t('wallet.availableBalance')}</p>
              <p className="text-4xl font-bold mt-1">
                {isLoading ? '...' : formatCurrency(wallet?.balance || 0)}
              </p>
            </div>
            {config.wallet_topup_enabled && (
              <Button onClick={() => setShowTopUp(!showTopUp)}>
                <Plus className="h-4 w-4 mr-2" />
                {t('wallet.topUp')}
              </Button>
            )}
          </div>
          <div className="grid grid-cols-3 gap-4 mt-6">
            <div className="text-center p-4 rounded-xl bg-muted/50">
              <p className="text-sm text-muted-foreground">{t('wallet.totalSpent')}</p>
              <p className="font-semibold">{formatCurrency(wallet?.total_spent || 0)}</p>
            </div>
            <div className="text-center p-4 rounded-xl bg-muted/50">
              <p className="text-sm text-muted-foreground">{t('wallet.topUps')}</p>
              <p className="font-semibold">{formatCurrency(wallet?.total_topups || 0)}</p>
            </div>
            <div className="text-center p-4 rounded-xl bg-muted/50">
              <p className="text-sm text-muted-foreground">{t('wallet.rewards')}</p>
              <p className="font-semibold">{formatCurrency(wallet?.rewards || 0)}</p>
            </div>
          </div>
        </CardContent>
      </Card>

      {showTopUp && config.wallet_topup_enabled && (
        <Card className="mb-8">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Smartphone className="h-5 w-5" />
              {t('wallet.topUpVia', { provider: 'Chapa' })}
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-4 gap-2">
              {config.quick_topup_amounts.map((amount) => (
                <Button
                  key={amount}
                  variant={topUpAmount === String(amount) ? 'default' : 'outline'}
                  onClick={() => setTopUpAmount(String(amount))}
                >
                  {formatCurrency(amount)}
                </Button>
              ))}
            </div>
            <div className="flex gap-2">
              <Input
                type="number"
                placeholder={t('wallet.customAmount')}
                value={topUpAmount}
                onChange={(e) => setTopUpAmount(e.target.value)}
                min="1"
              />
              <Button
                onClick={() => {
                  if (topUpAmount) topUpMutation.mutate(Number(topUpAmount))
                }}
                disabled={!topUpAmount || topUpMutation.isPending}
              >
                {topUpMutation.isPending ? t('common.processing') : t('wallet.payWith', { provider: 'Chapa' })}
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader>
          <CardTitle>{t('wallet.transactionHistory')}</CardTitle>
        </CardHeader>
        <CardContent>
          <ScrollArea className="h-96">
            <div className="space-y-3">
              {transactions?.length === 0 && (
                <p className="text-center text-muted-foreground py-8">{t('wallet.noTransactions')}</p>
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
                        {new Date(tx.created_at).toLocaleDateString()}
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
