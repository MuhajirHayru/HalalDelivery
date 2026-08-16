import { useEffect, useState } from 'react'
import { useSearchParams, useNavigate } from 'react-router-dom'
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { api } from '@/lib/axios'
import { CheckCircle, XCircle, Loader2 } from 'lucide-react'

function PaymentCallbackPage() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const [status, setStatus] = useState<'loading' | 'success' | 'failed'>('loading')
  const [txRef, setTxRef] = useState('')

  useEffect(() => {
    const tx_ref = searchParams.get('tx_ref')
    const paymentStatus = searchParams.get('status')
    setTxRef(tx_ref || '')

    if (tx_ref) {
      api.post('/payments/chapa/verify/', { tx_ref })
        .then((res) => {
          const v = res.data?.verification ?? res.data
          const ok = v?.success === true && v?.status === 'success'
          if (ok) {
            setStatus('success')
          } else {
            setStatus(paymentStatus === 'success' ? 'success' : 'failed')
          }
        })
        .catch(() => {
          if (paymentStatus === 'success') {
            setStatus('success')
          } else {
            setStatus('failed')
          }
        })
    } else {
      setStatus('failed')
    }
  }, [searchParams])

  return (
    <div className="min-h-screen flex items-center justify-center px-4">
      <Card className="max-w-md w-full">
        <CardHeader className="text-center">
          {status === 'loading' && (
            <>
              <Loader2 className="h-16 w-16 mx-auto text-primary animate-spin" />
              <CardTitle className="mt-4">Processing Payment...</CardTitle>
            </>
          )}
          {status === 'success' && (
            <>
              <CheckCircle className="h-16 w-16 mx-auto text-green-500" />
              <CardTitle className="mt-4">Payment Successful!</CardTitle>
            </>
          )}
          {status === 'failed' && (
            <>
              <XCircle className="h-16 w-16 mx-auto text-red-500" />
              <CardTitle className="mt-4">Payment Failed</CardTitle>
            </>
          )}
        </CardHeader>
        <CardContent className="text-center">
          {status === 'loading' && (
            <p className="text-muted-foreground">Verifying your payment with Chapa...</p>
          )}
          {status === 'success' && (
            <div className="space-y-2">
              <p className="text-muted-foreground">Your payment has been processed successfully.</p>
              {txRef && <p className="text-xs text-muted-foreground">Reference: {txRef}</p>}
            </div>
          )}
          {status === 'failed' && (
            <p className="text-muted-foreground">
              Your payment could not be processed. Please try again or use a different payment method.
            </p>
          )}
        </CardContent>
        <CardFooter className="flex gap-2 justify-center">
          {status === 'success' && (
            <>
              <Button onClick={() => navigate('/orders')}>View Orders</Button>
              <Button variant="outline" onClick={() => navigate('/dashboard')}>Dashboard</Button>
            </>
          )}
          {status === 'failed' && (
            <>
              <Button onClick={() => navigate('/checkout')}>Try Again</Button>
              <Button variant="outline" onClick={() => navigate('/cart')}>Back to Cart</Button>
            </>
          )}
          {status === 'loading' && (
            <Button variant="outline" onClick={() => navigate('/orders')}>Check Orders</Button>
          )}
        </CardFooter>
      </Card>
    </div>
  )
}

export default PaymentCallbackPage
