import threading
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import SignalProbe, SignalLog

# Used by the tests to prove that the receiver ran before save() returned.
SIGNAL_RECEIVER_FINISHED = False

@receiver(post_save, sender=SignalProbe)
def prove_signal_behavior(sender, instance, created, **kwargs):
    global SIGNAL_RECEIVER_FINISHED

    receiver_thread_id = threading.get_ident()
    # The caller's thread ID is supplied by the test through a temporary attribute.
    caller_thread_id = getattr(instance, "_caller_thread_id", "not-provided")

    SignalLog.objects.create(
        message="post_save receiver executed",
        caller_thread_id=str(caller_thread_id),
        receiver_thread_id=str(receiver_thread_id),
    )
    SIGNAL_RECEIVER_FINISHED = True
