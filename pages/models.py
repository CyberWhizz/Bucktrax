from django.db import models


class Inquery(models.Model):
    email = models.EmailField()
    message = models.CharField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
