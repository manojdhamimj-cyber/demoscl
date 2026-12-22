"""
Push Notification System for AVN School CMS
Sends web push notifications when content is published
"""

import json
import logging
import os
from concurrent.futures import ThreadPoolExecutor

from django.conf import settings

logger = logging.getLogger(__name__)


def get_vapid_claims():
    """Get VAPID claims for push notifications"""
    return {
        "sub": f"mailto:{settings.VAPID_ADMIN_EMAIL}"
    }


def send_push_notification(title, body, url="/", icon="/static/android-chrome-192x192.png", tag=None):
    """
    Send push notification to all active subscribers.
    
    Args:
        title: Notification title
        body: Notification body/message
        url: URL to open when notification is clicked
        icon: Icon URL for the notification
        tag: Optional tag to group/replace notifications
    
    Returns:
        tuple: (success_count, failure_count)
    """
    from pywebpush import webpush, WebPushException
    from cms.models import PushSubscription
    # Use VAPID private key from settings
    vapid_private_key = settings.VAPID_PRIVATE_KEY
    
    if not vapid_private_key:
        logger.warning("VAPID_PRIVATE_KEY not configured. Skipping push notifications.")
        return (0, 0)
    
    # Get all active subscriptions
    subscriptions = PushSubscription.objects.filter(is_active=True)
    
    if not subscriptions.exists():
        logger.info("No active push subscriptions found.")
        return (0, 0)
    
    # Get site config for logo
    from cms.models import SiteConfig
    config = SiteConfig.objects.first()
    
    # icon: The main large image (School Logo)
    # badge: The small silhouette icon (Must be transparent PNG for Android)
    logo_url = icon
    badge_url = "/static/badge.png"
    
    # Try to make URLs absolute if possible
    # In a real production environment, you'd use the Site domain or a setting
    # For now, we'll try to detect if we're on ngrok or local
    
    if config and config.school_logo:
        logo_url = config.school_logo.url
        if not logo_url.startswith('http'):
            # If not absolute, it might fail on some Android versions in PWA mode
            # We'll leave it for now but log it
            pass

    # Prepare notification payload
    payload = json.dumps({
        "title": title,
        "body": body,
        "url": url,
        "icon": logo_url,
        "badge": badge_url,
        "tag": tag or f"avn-{title[:20]}",
        "requireInteraction": True,
        "vibrate": [200, 100, 200, 100, 200, 100, 400],
        "silent": False,
        "renovate": True
    })
    
    logger.info(f"DEBUG: Push payload: {payload}")
    
    success_count = 0
    failure_count = 0
    failed_endpoints = []
    
    vapid_claims = get_vapid_claims()
    
    def send_to_subscriber(subscription):
        """Send notification to a single subscriber"""
        nonlocal success_count, failure_count
        
        subscription_info = {
            "endpoint": subscription.endpoint,
            "keys": {
                "p256dh": subscription.p256dh,
                "auth": subscription.auth
            }
        }
        
        try:
            webpush(
                subscription_info=subscription_info,
                data=payload,
                vapid_private_key=vapid_private_key,
                vapid_claims=vapid_claims,
                headers={"Urgency": "high", "TTL": "86400"} # High urgency and 24h TTL
            )
            return (True, subscription.id, None)
        except WebPushException as e:
            logger.error(f"Push notification failed for {subscription.endpoint[:50]}: {e}")
            # Check if subscription is expired/invalid
            if e.response and e.response.status_code in [404, 410]:
                return (False, subscription.id, "expired")
            return (False, subscription.id, str(e))
        except Exception as e:
            logger.error(f"Unexpected error sending push: {e}")
            return (False, subscription.id, str(e))
    
    # Send notifications in parallel for better performance
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(send_to_subscriber, subscriptions))
    
    for success, sub_id, error in results:
        if success:
            success_count += 1
        else:
            failure_count += 1
            if error == "expired":
                failed_endpoints.append(sub_id)
    
    # Deactivate expired subscriptions
    if failed_endpoints:
        PushSubscription.objects.filter(id__in=failed_endpoints).update(is_active=False)
        logger.info(f"Deactivated {len(failed_endpoints)} expired subscriptions")
    
    logger.info(f"Push notifications sent: {success_count} success, {failure_count} failed")
    return (success_count, failure_count)


def notify_new_post(post):
    """Send notification when a new blog post is published"""
    from cms.models import NotificationLog
    
    title = "📝 New Blog Post"
    body = post.title[:100]
    url = post.get_absolute_url()
    
    success, failure = send_push_notification(
        title=title,
        body=body,
        url=url,
        tag=f"post-{post.id}"
    )
    
    # Log the notification
    NotificationLog.objects.create(
        notification_type='post',
        title=title,
        body=body,
        url=url,
        content_id=post.id,
        success_count=success,
        failure_count=failure
    )
    
    return (success, failure)


def notify_new_result(result_batch):
    """Send notification when exam results are published"""
    from cms.models import NotificationLog
    
    title = "📊 Exam Results Published"
    body = f"{result_batch.title} - {result_batch.get_level_display()}"
    url = f"/academics/results/{result_batch.slug}/"
    
    success, failure = send_push_notification(
        title=title,
        body=body,
        url=url,
        tag=f"result-{result_batch.id}"
    )
    
    # Log the notification
    NotificationLog.objects.create(
        notification_type='result',
        title=title,
        body=body,
        url=url,
        content_id=result_batch.id,
        success_count=success,
        failure_count=failure
    )
    
    return (success, failure)


def notify_new_routine(routine):
    """Send notification when exam routine is published"""
    from cms.models import NotificationLog
    
    title = "📅 New Exam Routine"
    body = routine.title[:100]
    url = "/academics/routines/"
    
    success, failure = send_push_notification(
        title=title,
        body=body,
        url=url,
        tag=f"routine-{routine.id}"
    )
    
    # Log the notification
    NotificationLog.objects.create(
        notification_type='routine',
        title=title,
        body=body,
        url=url,
        content_id=routine.id,
        success_count=success,
        failure_count=failure
    )
    
    return (success, failure)


def notify_new_notice(notice):
    """Send notification for high-priority notices"""
    from cms.models import NotificationLog
    
    title = "📢 Important Notice"
    body = notice.title[:100]
    url = f"/notices/{notice.slug}/"
    
    success, failure = send_push_notification(
        title=title,
        body=body,
        url=url,
        tag=f"notice-{notice.id}"
    )
    
    # Log the notification
    NotificationLog.objects.create(
        notification_type='notice',
        title=title,
        body=body,
        url=url,
        content_id=notice.id,
        success_count=success,
        failure_count=failure
    )
    
    return (success, failure)

def notify_new_event(event):
    """Send notification when a new event is published"""
    from cms.models import NotificationLog
    
    title = "📅 New Event"
    body = f"{event.title} - {event.start_date.strftime('%b %d, %Y')}"
    url = f"/events/{event.slug}/"
    
    success, failure = send_push_notification(
        title=title,
        body=body,
        url=url,
        tag=f"event-{event.id}"
    )
    
    # Log the notification
    NotificationLog.objects.create(
        notification_type='event',
        title=title,
        body=body,
        url=url,
        content_id=event.id,
        success_count=success,
        failure_count=failure
    )
    
    return (success, failure)
    
def notify_new_career(career):
    """Send notification when a new job opening is published"""
    from cms.models import NotificationLog
    
    title = "💼 New Job Opening"
    body = f"{career.title} - {career.get_job_type_display()}"
    url = "/careers/"
    
    success, failure = send_push_notification(
        title=title,
        body=body,
        url=url,
        tag=f"career-{career.id}"
    )
    
    # Log the notification
    NotificationLog.objects.create(
        notification_type='career',
        title=title,
        body=body,
        url=url,
        content_id=career.id,
        success_count=success,
        failure_count=failure
    )
    
    return (success, failure)
