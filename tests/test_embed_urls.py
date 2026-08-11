import unittest

from constants import DEFAULT_PROFILE_IMAGE_URL
from discord_helpers import build_embed_message
from scraping import normalize_http_url


def scrape_result():
    return (
        True,
        "Example Film",
        "2026",
        "4.5",
        False,
        "https://letterboxd.com/example/film/example-film/",
        False,
        "https://example.com/poster.jpg",
        "unused",
    )


class ProfileImageUrlTests(unittest.TestCase):
    def test_protocol_relative_image_url_is_normalized(self):
        self.assertEqual(
            normalize_http_url(
                "//a.ltrbxd.com/avatar.jpg", "https://letterboxd.com/example/"
            ),
            "https://a.ltrbxd.com/avatar.jpg",
        )

    def test_non_http_image_url_is_rejected(self):
        self.assertFalse(
            normalize_http_url(
                "data:image/gif;base64,abc", "https://letterboxd.com/example/"
            )
        )

    def test_missing_profile_image_uses_default_in_embed(self):
        embeds, _ = build_embed_message(
            scrape_result(),
            "https://letterboxd.com/example/",
            "example",
            False,
        )

        self.assertEqual(
            embeds[0].to_dict()["author"]["icon_url"],
            DEFAULT_PROFILE_IMAGE_URL,
        )

    def test_valid_profile_image_is_kept_in_embed(self):
        embeds, _ = build_embed_message(
            scrape_result(),
            "https://letterboxd.com/example/",
            "example",
            "https://a.ltrbxd.com/avatar.jpg",
        )

        self.assertEqual(
            embeds[0].to_dict()["author"]["icon_url"],
            "https://a.ltrbxd.com/avatar.jpg",
        )


if __name__ == "__main__":
    unittest.main()
