from django.db import models


class Inquiry(models.Model):
    email = models.EmailField()
    message = models.CharField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
