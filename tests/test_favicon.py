"""Favorittikonet er lenket fra basismalen og finnes som statisk fil (story 6.8 del 4, F1)."""

from django.contrib.staticfiles import finders
from django.test import TestCase


class FaviconTest(TestCase):
    def test_siden_lenker_til_ikonet(self):
        svar = self.client.get("/")
        self.assertContains(svar, 'rel="icon"')
        self.assertContains(svar, "favicon.svg")

    def test_ikonfilen_finnes_og_er_svg(self):
        sti = finders.find("favicon.svg")
        self.assertIsNotNone(sti)
        self.assertIn("<svg", open(sti, encoding="utf-8").read())
