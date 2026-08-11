import unittest
from unittest.mock import MagicMock, patch

from constants import DEFAULT_PROFILE_IMAGE_URL
from database import backfill_default_profile_images


class ProfileImageBackfillTests(unittest.TestCase):
    @patch("database.get_db_connection")
    def test_backfill_updates_only_false_like_profile_images(self, get_connection):
        connection = MagicMock()
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.rowcount = 7
        get_connection.return_value = connection

        updated_count = backfill_default_profile_images(
            DEFAULT_PROFILE_IMAGE_URL
        )

        self.assertEqual(updated_count, 7)
        query, params = cursor.execute.call_args.args
        self.assertIn("profile_image IS NULL", query)
        self.assertIn("lower(btrim(profile_image))", query)
        self.assertEqual(params, (DEFAULT_PROFILE_IMAGE_URL,))
        connection.commit.assert_called_once_with()
        connection.close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
