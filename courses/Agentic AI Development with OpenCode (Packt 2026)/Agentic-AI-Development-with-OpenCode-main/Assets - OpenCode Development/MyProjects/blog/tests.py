from django.test import TestCase
from django.urls import reverse

from .models import Post, public_posts


class PublicPostsHelperTests(TestCase):
    def setUp(self):
        self.public = Post.objects.create(
            title="Public post",
            slug="public-post",
            author="Admin",
            content="Visible content",
            is_public=True,
        )
        self.private = Post.objects.create(
            title="Private post",
            slug="private-post",
            author="Admin",
            content="Hidden content",
            is_public=False,
        )

    def test_public_posts_returns_only_public_posts(self):
        results = list(public_posts())

        self.assertEqual(results, [self.public])


class SearchViewTests(TestCase):
    def setUp(self):
        self.public = Post.objects.create(
            title="Django public post",
            slug="django-public",
            author="Admin",
            content="A readable article.",
            is_public=True,
        )
        self.private = Post.objects.create(
            title="Django private post",
            slug="django-private",
            author="Admin",
            content="A secret article.",
            is_public=False,
        )

    def test_search_excludes_private_posts(self):
        response = self.client.get(reverse("search"), {"q": "Django"})

        self.assertEqual(response.status_code, 200)
        results = list(response.context["results"])
        self.assertIn(self.public, results)
        self.assertNotIn(self.private, results)

    def test_search_matches_title_and_content(self):
        title_match = Post.objects.create(
            title="Unique title term",
            slug="title-match",
            author="Admin",
            content="Nothing relevant here.",
            is_public=True,
        )
        content_match = Post.objects.create(
            title="Nothing relevant here",
            slug="content-match",
            author="Admin",
            content="Contains the unicorn term.",
            is_public=True,
        )

        title_response = self.client.get(reverse("search"), {"q": "Unique title term"})
        content_response = self.client.get(reverse("search"), {"q": "unicorn"})

        self.assertIn(title_match, list(title_response.context["results"]))
        self.assertIn(content_match, list(content_response.context["results"]))

    def test_empty_query_lists_all_public_posts(self):
        response = self.client.get(reverse("search"))

        self.assertEqual(response.status_code, 200)
        results = list(response.context["results"])
        self.assertIn(self.public, results)
        self.assertNotIn(self.private, results)
