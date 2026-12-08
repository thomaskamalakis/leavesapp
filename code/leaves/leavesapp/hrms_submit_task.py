"""Optional integration with an external HRMS through a Celery/RabbitMQ broker.

Set HRMS_BROKER_URL (e.g. pyamqp://user:pass@host:5672/vhost) to enable it.
When it is not set, leave events are silently not forwarded.
"""
import os
import logging

HRMS_BROKER_URL = os.environ.get('HRMS_BROKER_URL', '')

if HRMS_BROKER_URL:
    from celery import Celery

    hrms = Celery('leaves_task_submitter', broker=HRMS_BROKER_URL)
    hrms.conf.task_create_missing_queues = False
    hrms.conf.task_default_exchange = 'leaves'
    hrms.conf.task_default_exchange_type = 'fanout'
    hrms.conf.task_default_routing_key = ''
else:
    class _DisabledHRMS:
        def send_task(self, name, *args, **kwargs):
            logging.debug(f"HRMS integration disabled; not sending task {name}")

    hrms = _DisabledHRMS()
