from django.db import models

class SignalProbe(models.Model):
    name = models.CharField(max_length=100)

class SignalLog(models.Model):
    message = models.CharField(max_length=200)
    caller_thread_id = models.CharField(max_length=50)
    receiver_thread_id = models.CharField(max_length=50)
