from django.contrib import admin
from .models import Watchlist


@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "tmdb_id", "date_added")
    search_fields = ("title", "user__username")
