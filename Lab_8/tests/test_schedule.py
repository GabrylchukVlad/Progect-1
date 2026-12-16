import unittest

from services.schedule import ScheduleDataError, ScheduleSnapshot, _read_option


class ScheduleParsingTests(unittest.TestCase):
    def test_reads_schedule_image_and_update_time(self) -> None:
        payload = {
            "hydra:member": [
                {
                    "option_key": "pw_gpv_image_today",
                    "value": "/media/2026/12/today.png",
                    "date": "2026-12-16T21:09:46+00:00",
                }
            ]
        }

        self.assertEqual(
            _read_option(payload, "pw_gpv_image_today"),
            ("/media/2026/12/today.png", "2026-12-16T21:09:46+00:00"),
        )

    def test_reads_plain_json_array_from_schedule_api(self) -> None:
        payload = [
            {
                "option_key": "pw_gpv_image_tomorrow",
                "value": "/media/2026/12/tomorrow.png",
                "date": "2026-12-16T21:09:46+00:00",
            }
        ]

        self.assertEqual(
            _read_option(payload, "pw_gpv_image_tomorrow"),
            ("/media/2026/12/tomorrow.png", "2026-12-16T21:09:46+00:00"),
        )

    def test_rejects_missing_schedule(self) -> None:
        with self.assertRaises(ScheduleDataError):
            _read_option({"hydra:member": []}, "pw_gpv_image_today")

    def test_rejects_external_image_path(self) -> None:
        payload = {
            "hydra:member": [
                {
                    "option_key": "pw_gpv_image_today",
                    "value": "//example.com/fake.png",
                    "date": "2026-12-16T21:09:46+00:00",
                }
            ]
        }

        with self.assertRaises(ScheduleDataError):
            _read_option(payload, "pw_gpv_image_today")

    def test_snapshot_urls_point_to_publisher_api(self) -> None:
        snapshot = ScheduleSnapshot(
            today_path="/media/today.png",
            today_updated="today",
            tomorrow_path="/media/tomorrow.png",
            tomorrow_updated="tomorrow",
        )

        self.assertEqual(
            snapshot.today_url,
            "https://api-voe-poweron.inneti.net/media/today.png",
        )
        self.assertEqual(
            snapshot.tomorrow_url,
            "https://api-voe-poweron.inneti.net/media/tomorrow.png",
        )


if __name__ == "__main__":
    unittest.main()
