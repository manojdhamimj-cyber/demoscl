"""
Django Signals for Push Notifications
Auto-trigger notifications when content is published
"""

import logging
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

logger = logging.getLogger(__name__)


# Track previous state to detect publish changes
_previous_published_state = {}

def get_previous_state_key(instance):
    return f"{instance.__class__.__name__.lower()}_{instance.pk}"


@receiver(pre_save, sender='cms.Post')
def track_post_published_state(sender, instance, **kwargs):
    """Track if post was previously unpublished"""
    if instance.pk:
        try:
            old_instance = sender.objects.get(pk=instance.pk)
            _previous_published_state[f'post_{instance.pk}'] = old_instance.is_published
        except sender.DoesNotExist:
            pass


@receiver(post_save, sender='cms.Post')
def notify_on_post_publish(sender, instance, created, **kwargs):
    """Send notification when a blog post is published"""
    from cms.notifications import notify_new_post
    
    key = f'post_{instance.pk}'
    was_published = _previous_published_state.get(key, False)
    
    # Only notify if:
    # 1. Post is now published AND
    # 2. Either it's new OR it was previously unpublished
    if instance.is_published and (created or not was_published):
        try:
            success, failure = notify_new_post(instance)
            logger.info(f"Post notification sent: {success} success, {failure} failed")
        except Exception as e:
            logger.error(f"Failed to send post notification: {e}")
    
    # Clean up tracking
    if key in _previous_published_state:
        del _previous_published_state[key]


@receiver(pre_save, sender='cms.ResultBatch')
def track_result_published_state(sender, instance, **kwargs):
    """Track if result batch was previously unpublished"""
    if instance.pk:
        try:
            old_instance = sender.objects.get(pk=instance.pk)
            _previous_published_state[f'result_{instance.pk}'] = old_instance.is_published
        except sender.DoesNotExist:
            pass


@receiver(post_save, sender='cms.ResultBatch')
def notify_on_result_publish(sender, instance, created, **kwargs):
    """Send notification when exam results are published"""
    from cms.notifications import notify_new_result
    
    key = f'result_{instance.pk}'
    was_published = _previous_published_state.get(key, False)
    
    # Only notify if:
    # 1. Results are now published AND
    # 2. Either it's new OR it was previously unpublished
    if instance.is_published and (created or not was_published):
        try:
            success, failure = notify_new_result(instance)
            logger.info(f"Result notification sent: {success} success, {failure} failed")
        except Exception as e:
            logger.error(f"Failed to send result notification: {e}")
    
    # Clean up tracking
    if key in _previous_published_state:
        del _previous_published_state[key]


@receiver(pre_save, sender='cms.ExamRoutine')
def track_routine_published_state(sender, instance, **kwargs):
    """Track if exam routine was previously unpublished"""
    if instance.pk:
        try:
            old_instance = sender.objects.get(pk=instance.pk)
            _previous_published_state[f'routine_{instance.pk}'] = old_instance.is_published
        except sender.DoesNotExist:
            pass


@receiver(post_save, sender='cms.ExamRoutine')
def notify_on_routine_publish(sender, instance, created, **kwargs):
    """Send notification when exam routine is published"""
    from cms.notifications import notify_new_routine
    
    key = f'routine_{instance.pk}'
    was_published = _previous_published_state.get(key, False)
    
    # Only notify if:
    # 1. Routine is now published AND
    # 2. Either it's new OR it was previously unpublished
    if instance.is_published and (created or not was_published):
        try:
            success, failure = notify_new_routine(instance)
            logger.info(f"Routine notification sent: {success} success, {failure} failed")
        except Exception as e:
            logger.error(f"Failed to send routine notification: {e}")
    
    # Clean up tracking
    if key in _previous_published_state:
        del _previous_published_state[key]


@receiver(pre_save, sender='cms.Notice')
def track_notice_state(sender, instance, **kwargs):
    """Track if notice was previously inactive"""
    if instance.pk:
        try:
            old_instance = sender.objects.get(pk=instance.pk)
            _previous_published_state[f'notice_{instance.pk}'] = old_instance.is_active
        except sender.DoesNotExist:
            pass


@receiver(post_save, sender='cms.Notice')
def notify_on_notice_publish(sender, instance, created, **kwargs):
    """Send notification for high-priority notices"""
    from cms.notifications import notify_new_notice
    
    key = f'notice_{instance.pk}'
    was_active = _previous_published_state.get(key, False)
    
    # Only notify if:
    # 1. Notice is now active AND
    # 2. Either it's new OR it was previously inactive
    if instance.is_active and (created or not was_active):
        try:
            success, failure = notify_new_notice(instance)
            logger.info(f"Notice notification sent: {success} success, {failure} failed")
        except Exception as e:
            logger.error(f"Failed to send notice notification: {e}")
    
    # Clean up tracking
    if key in _previous_published_state:
        del _previous_published_state[key]

@receiver(pre_save, sender='cms.Event')
def track_event_state(sender, instance, **kwargs):
    """Track if event was previously inactive"""
    if instance.pk:
        try:
            old_instance = sender.objects.get(pk=instance.pk)
            _previous_published_state[f'event_{instance.pk}'] = old_instance.is_active
        except sender.DoesNotExist:
            pass


@receiver(post_save, sender='cms.Event')
def notify_on_event_publish(sender, instance, created, **kwargs):
    """Send notification when an event is published"""
    from cms.notifications import notify_new_event
    
    # Use helper or direct key
    key = f'event_{instance.pk}'
    
    # If it's a new instance, was_active is False by default
    was_active = _previous_published_state.get(key, False)
    
    logger.info(f"NOTIFICATION CHECK: Event '{instance.title}' (ID: {instance.pk})")
    logger.info(f"  - Created: {created}")
    logger.info(f"  - Is Active: {instance.is_active}")
    logger.info(f"  - Previous State (Was Active): {was_active}")
    
    should_notify = False
    
    # CASE 1: New event created and is active
    if created and instance.is_active:
        should_notify = True
        logger.info("  -> DECISION: SEND (New active event)")
        
    # CASE 2: Existing event updated from inactive to active
    elif not created and instance.is_active and not was_active:
        should_notify = True
        logger.info("  -> DECISION: SEND (Changed from inactive to active)")
        
    else:
        logger.info("  -> DECISION: SKIP")

    if should_notify:
        try:
            # Run in a separate thread if possible, or just call directly
            # For now direct call to ensure it runs
            success, failure = notify_new_event(instance)
            logger.info(f"  -> RESULT: Sent {success}, Failed {failure}")
        except Exception as e:
            logger.error(f"  -> ERROR: Failed to send notification: {e}", exc_info=True)
    
    # Clean up tracking
    if key in _previous_published_state:
        del _previous_published_state[key]


@receiver(pre_save, sender='cms.Career')
def track_career_state(sender, instance, **kwargs):
    """Track if career was previously unpublished"""
    if instance.pk:
        try:
            old_instance = sender.objects.get(pk=instance.pk)
            _previous_published_state[f'career_{instance.pk}'] = old_instance.is_published
        except sender.DoesNotExist:
            pass


@receiver(post_save, sender='cms.Career')
def notify_on_career_publish(sender, instance, created, **kwargs):
    """Send notification when a career is published"""
    from cms.notifications import notify_new_career
    
    key = f'career_{instance.pk}'
    was_published = _previous_published_state.get(key, False)
    
    # Only notify if:
    # 1. Career is now published AND
    # 2. Either it's new OR it was previously unpublished
    if instance.is_published and (created or not was_published):
        try:
            success, failure = notify_new_career(instance)
            logger.info(f"Career notification sent: {success} success, {failure} failed")
        except Exception as e:
            logger.error(f"Failed to send career notification: {e}")
    
    # Clean up tracking
    if key in _previous_published_state:
        del _previous_published_state[key]
