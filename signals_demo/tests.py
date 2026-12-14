import threading
from django.test import TransactionTestCase
from django.db import transaction

from .models import SignalProbe, SignalLog
from . import signals
from .rectangle import Rectangle


class DjangoSignalBehaviorTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        signals.SIGNAL_RECEIVER_FINISHED = False

    def test_q1_receiver_runs_synchronously_before_save_returns(self):
        probe = SignalProbe(name="sync proof")
        probe._caller_thread_id = threading.get_ident()

        probe.save()

        # If the receiver were deferred/asynchronous, this immediate assertion
        # would not be guaranteed to be true.
        self.assertTrue(signals.SIGNAL_RECEIVER_FINISHED)
        self.assertEqual(SignalLog.objects.count(), 1)

    def test_q2_sync_receiver_runs_in_callers_thread(self):
        caller_thread_id = threading.get_ident()
        probe = SignalProbe(name="thread proof")
        probe._caller_thread_id = caller_thread_id

        probe.save()

        log = SignalLog.objects.get()
        self.assertEqual(log.caller_thread_id, str(caller_thread_id))
        self.assertEqual(log.receiver_thread_id, str(caller_thread_id))

    def test_q3_receiver_database_write_is_rolled_back_with_caller(self):
        self.assertEqual(SignalLog.objects.count(), 0)

        try:
            with transaction.atomic():
                probe = SignalProbe(name="transaction proof")
                probe._caller_thread_id = threading.get_ident()
                probe.save()

                # post_save receiver has already inserted this row,
                # inside the same transaction.
                self.assertEqual(SignalLog.objects.count(), 1)
                raise RuntimeError("Force the outer transaction to roll back")
        except RuntimeError:
            pass

        # Both the SignalProbe save and receiver's SignalLog insert were
        # rolled back together.
        self.assertEqual(SignalProbe.objects.count(), 0)
        self.assertEqual(SignalLog.objects.count(), 0)


class RectangleTests(TransactionTestCase):
    def test_rectangle_iteration_order_and_values(self):
        rectangle = Rectangle(10, 5)
        self.assertEqual(
            list(rectangle),
            [{"length": 10}, {"width": 5}],
        )
