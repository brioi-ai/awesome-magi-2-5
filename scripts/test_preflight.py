import asyncio
import unittest

from magi25_batch_70refs import RefSpec, estimate_cost_usd, submit_and_poll, validate_request


class Magi25PreflightTests(unittest.TestCase):
    def test_valid_70_refs_passes(self):
        refs = (
            [RefSpec("image", f"img_{i}.png") for i in range(50)]
            + [RefSpec("video", f"vid_{i}.mp4", duration_sec=3.0) for i in range(10)]
            + [RefSpec("audio", f"aud_{i}.mp3", duration_sec=3.0) for i in range(10)]
        )
        validate_request("Using @图片1 and @视频1", refs, duration=10, aspect_ratio="21:9")

    def test_rejects_gif(self):
        with self.assertRaisesRegex(ValueError, "GIF"):
            validate_request("test", [RefSpec("image", "anim.gif")])

    def test_rejects_over_50_images(self):
        refs = [RefSpec("image", f"img_{i}.webp") for i in range(51)]
        with self.assertRaisesRegex(ValueError, "max 50 images"):
            validate_request("test", refs)

    def test_rejects_short_video_and_over_30s_total(self):
        with self.assertRaisesRegex(ValueError, "2-30s"):
            validate_request("test", [RefSpec("video", "short.mp4", duration_sec=1.5)])
        with self.assertRaisesRegex(ValueError, "exceeds 30s"):
            validate_request(
                "test",
                [RefSpec("video", "a.mp4", duration_sec=16.0), RefSpec("video", "b.mp4", duration_sec=16.0)],
            )

    def test_flat_1_6x_estimate_ignores_ref_duration(self):
        self.assertAlmostEqual(estimate_cost_usd(5, False), 0.3675)
        self.assertAlmostEqual(estimate_cost_usd(5, True), 0.588)

    def test_dry_run_returns_quote_without_network(self):
        res = asyncio.run(
            submit_and_poll(
                "Using @图片1 with @视频1",
                [RefSpec("image", "hero.png"), RefSpec("video", "cam.mp4", duration_sec=30.0)],
                duration=5,
                dry_run=True,
            )
        )
        self.assertTrue(res["dry_run"])
        self.assertAlmostEqual(res["estimated_usd_magi_group"], 0.588)


if __name__ == "__main__":
    unittest.main()
