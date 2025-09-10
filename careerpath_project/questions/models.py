from django.db import models

class Question(models.Model):
    text = models.TextField()
    category = models.CharField(max_length=50, blank=True, null=True)  # e.g., IT, Business, Arts
    hate_next = models.IntegerField(blank=True, null=True)  # ID of next question if "Hate it"
    dislike_next = models.IntegerField(blank=True, null=True)
    neutral_next = models.IntegerField(blank=True, null=True)
    like_next = models.IntegerField(blank=True, null=True)
    love_next = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return self.text
