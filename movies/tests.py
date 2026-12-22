from datetime import date
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse
from .models import Watchlist


class CineScopeTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="filmfan", password="A-strong-password-29")

    def test_watchlist_requires_login(self):
        response = self.client.get(reverse("watchlist"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_watchlist_is_private_to_logged_in_user(self):
        other = User.objects.create_user(username="other", password="A-strong-password-29")
        Watchlist.objects.create(user=other, tmdb_id=101, title="Other person's film")
        self.client.force_login(self.user)
        response = self.client.get(reverse("watchlist"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Other person's film")

    def test_watchlist_prevents_duplicate_user_movie(self):
        Watchlist.objects.create(user=self.user, tmdb_id=101, title="Film")
        with self.assertRaises(IntegrityError):
            Watchlist.objects.create(user=self.user, tmdb_id=101, title="Film again")

    def test_homepage_shows_clear_configuration_message_without_api_key(self):
        with self.settings(TMDB_API_KEY=""):
            response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "TMDB is not configured")

    def test_registration_creates_user(self):
        response = self.client.post(reverse("register"), {
            "username": "newviewer", "email": "viewer@example.com",
            "password1": "A-strong-password-29", "password2": "A-strong-password-29",
        })
        self.assertRedirects(response, reverse("home"))
        self.assertTrue(User.objects.filter(username="newviewer").exists())
