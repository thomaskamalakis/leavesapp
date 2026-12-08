from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Leave
from .hrms_submit_task import hrms
import logging

@receiver(post_delete, sender=Leave)
def leave_delete_to_hrms(sender, instance, **kwargs):
    try:
        hrms.send_task(
            'timesheets.tasks.delete_leave',
            kwargs={'leave_id': instance.id},            
        )
    except Exception as e:
        logging.warning(f"Failed to send deletion of leave with id {instance.id} to HRMS: {e}")