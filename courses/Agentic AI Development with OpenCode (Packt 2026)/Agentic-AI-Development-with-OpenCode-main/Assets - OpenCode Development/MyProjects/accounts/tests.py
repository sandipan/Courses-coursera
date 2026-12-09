from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Profile


class EditProfileAuthTests(TestCase):
    def test_anonymous_edit_profile_redirects_to_login(self):
        response = self.client.get(reverse("edit_profile"))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('edit_profile')}",
        )


class EditProfileProfileTests(TestCase):
    def test_edit_profile_creates_missing_profile(self):
        user = User.objects.create_user(username="noprofile", password="test-pass-123")
        self.client.force_login(user)
        Profile.objects.filter(user=user).delete()

        response = self.client.get(reverse("edit_profile"))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(Profile.objects.filter(user=user).exists())


class ProfileSignalTests(TestCase):
    def test_user_creation_creates_profile(self):
        user = User.objects.create_user(username="newuser", password="test-pass-123")

        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_saving_user_does_not_duplicate_profile(self):
        user = User.objects.create_user(username="resave", password="test-pass-123")

        user.save()

        self.assertEqual(Profile.objects.filter(user=user).count(), 1)

    def test_saving_user_recreates_deleted_profile(self):
        user = User.objects.create_user(username="deleted", password="test-pass-123")
        Profile.objects.filter(user=user).delete()

        user.save()

        self.assertTrue(Profile.objects.filter(user=user).exists())
