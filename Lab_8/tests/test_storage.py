import tempfile
import unittest
from pathlib import Path

from services.schedule import ScheduleSnapshot
from services.storage import Storage


class StorageTests(unittest.TestCase):
    def test_subscribers_and_snapshot_survive_database_reopen(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bot.sqlite3"
            storage = Storage(path)
            storage.initialize()
            storage.add_subscriber(123)
            storage.add_subscriber(123)
            snapshot = ScheduleSnapshot(
                today_path="/media/today.png",
                today_updated="today",
                tomorrow_path="/media/tomorrow.png",
                tomorrow_updated="tomorrow",
            )
            storage.save_snapshot(snapshot)

            reopened = Storage(path)
            self.assertEqual(reopened.get_subscribers(), [123])
            self.assertEqual(reopened.get_snapshot(), snapshot)
            self.assertTrue(reopened.remove_subscriber(123))
            self.assertFalse(reopened.remove_subscriber(123))
            self.assertEqual(reopened.get_subscribers(), [])


if __name__ == "__main__":
    unittest.main()
