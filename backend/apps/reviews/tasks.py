from celery import shared_task


@shared_task
def send_review_notification(review_id):
    pass
