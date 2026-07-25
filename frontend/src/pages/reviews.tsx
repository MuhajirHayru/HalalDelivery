import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Rating } from '@/components/features/rating'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import { Star, Send } from 'lucide-react'
import { formatDistance } from '@/lib/utils'
import { Link } from 'react-router-dom'
import { cn } from '@/lib/utils'

const reviewSchema = z.object({
  rating: z.number().min(1).max(5),
  comment: z.string().min(10, 'Review must be at least 10 characters'),
})

type ReviewForm = z.infer<typeof reviewSchema>

interface Review {
  id: number
  rating: number
  comment: string
  user: { fullName: string }
  createdAt: string
}

function ReviewsPage() {
  const { toast } = useToast()
  const queryClient = useQueryClient()
  const [selectedRestaurant, setSelectedRestaurant] = useState<number | null>(null)

  const { data: reviews, isLoading } = useQuery({
    queryKey: ['reviews'],
    queryFn: async () => {
      const response = await api.get('/reviews/')
      return response.data.results as Review[]
    },
  })

  const { data: restaurants } = useQuery({
    queryKey: ['restaurants'],
    queryFn: async () => {
      const response = await api.get('/restaurants/')
      return response.data.results
    },
  })

  const createReviewMutation = useMutation({
    mutationFn: async (data: ReviewForm) => {
      const response = await api.post('/reviews/', {
        ...data,
        restaurantId: selectedRestaurant,
      })
      return response.data
    },
    onSuccess: () => {
      toast.success('Review submitted successfully')
      queryClient.invalidateQueries({ queryKey: ['reviews'] })
    },
    onError: () => {
      toast.error('Failed to submit review')
    },
  })

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-2">Reviews</h1>
      <p className="text-muted-foreground mb-8">Share your experience and see what others think</p>

      <Tabs defaultValue="write" className="space-y-6">
        <TabsList>
          <TabsTrigger value="write">Write a Review</TabsTrigger>
          <TabsTrigger value="my-reviews">My Reviews</TabsTrigger>
        </TabsList>

        <TabsContent value="write">
          <Card>
            <CardHeader>
              <CardTitle>Write a Review</CardTitle>
            </CardHeader>
            <CardContent>
              <ReviewForm />
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="my-reviews">
          <div className="space-y-4">
            {isLoading ? (
              Array.from({ length: 3 }).map((_, i) => (
                <Card key={i}>
                  <CardContent className="p-6 animate-pulse">
                    <div className="h-4 bg-muted rounded w-1/3 mb-2" />
                    <div className="h-3 bg-muted rounded w-1/2" />
                  </CardContent>
                </Card>
              ))
            ) : reviews && reviews.length > 0 ? (
              reviews.map((review) => (
                <Card key={review.id}>
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between">
                      <div className="space-y-2">
                        <Rating value={review.rating} count={0} />
                        <p className="text-sm text-muted-foreground">
                          {review.user.fullName} - {formatDistance(new Date(review.createdAt).getTime() / 1000)}
                        </p>
                        <p>{review.comment}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))
            ) : (
              <div className="text-center py-12 text-muted-foreground">
                <Star className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <p>You haven't written any reviews yet</p>
              </div>
            )}
          </div>
        </TabsContent>
      </Tabs>
    </div>
  )
}

function ReviewForm() {
  const { toast } = useToast()
  const queryClient = useQueryClient()
  const [rating, setRating] = useState(0)

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<ReviewForm>({
    resolver: zodResolver(reviewSchema),
  })

  const createReviewMutation = useMutation({
    mutationFn: async (data: ReviewForm) => {
      const response = await api.post('/reviews/', {
        ...data,
      })
      return response.data
    },
    onSuccess: () => {
      toast.success('Review submitted successfully')
      queryClient.invalidateQueries({ queryKey: ['reviews'] })
      reset()
    },
    onError: () => {
      toast.error('Failed to submit review')
    },
  })

  const onSubmit = (data: ReviewForm) => {
    createReviewMutation.mutate({ ...data, rating })
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
      <div className="space-y-2">
        <label className="text-sm font-medium">Restaurant</label>
        <select className="w-full h-9 rounded-md border border-input bg-transparent px-3 py-1 text-sm">
          <option value="">Select a restaurant</option>
        </select>
      </div>
      <div className="space-y-2">
        <label className="text-sm font-medium">Rating</label>
        <div className="flex gap-1">
          {[1, 2, 3, 4, 5].map((star) => (
            <button
              key={star}
              type="button"
              onClick={() => setRating(star)}
              className="p-1"
            >
              <Star
                className={cn(
                  'h-6 w-6 transition-colors',
                  star <= rating ? 'fill-yellow-400 text-yellow-400' : 'text-muted-foreground'
                )}
              />
            </button>
          ))}
        </div>
        <input type="hidden" {...register('rating', { value: rating })} />
      </div>
      <div className="space-y-2">
        <label className="text-sm font-medium">Your Review</label>
        <Textarea
          {...register('comment')}
          placeholder="Share your experience..."
          rows={4}
        />
        {errors.comment && (
          <p className="text-sm text-destructive">{errors.comment.message}</p>
        )}
      </div>
      <Button type="submit" disabled={isSubmitting || rating === 0}>
        <Send className="h-4 w-4 mr-2" />
        {isSubmitting ? 'Submitting...' : 'Submit Review'}
      </Button>
    </form>
  )
}

export default ReviewsPage
