from django.conf import settings
from django.db import models


class Watchlist(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="watchlist")
    tmdb_id = models.PositiveIntegerField()
    title = models.CharField(max_length=255)
    poster_path = models.CharField(max_length=255, blank=True)
    release_date = models.DateField(null=True, blank=True)
    rating = models.FloatField(default=0)
    date_added = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_added"]
        constraints = [models.UniqueConstraint(fields=["user", "tmdb_id"], name="unique_user_movie_watchlist")]

    def __str__(self):
        return f"{self.title} — {self.user}"
