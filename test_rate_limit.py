"""The per-visitor search limit that protects the free Gemini quota."""
import unittest

import rate_limit


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


def make_window(limit=3, window=60):
    clock = FakeClock()
    return rate_limit.SlidingWindow(limit=limit, window_seconds=window, clock=clock), clock


class SlidingWindowTests(unittest.TestCase):
    def test_calls_up_to_the_limit_are_allowed(self):
        window, _ = make_window()
        self.assertEqual([window.allow("1.2.3.4") for _ in range(3)], [True] * 3)

    def test_one_call_over_the_limit_is_refused(self):
        window, _ = make_window()
        for _ in range(3):
            window.allow("1.2.3.4")
        self.assertFalse(window.allow("1.2.3.4"))

    def test_addresses_do_not_share_a_counter(self):
        window, _ = make_window()
        for _ in range(3):
            window.allow("1.2.3.4")
        self.assertTrue(window.allow("5.6.7.8"))

    def test_the_window_slides(self):
        window, clock = make_window()
        for _ in range(3):
            window.allow("1.2.3.4")
        self.assertFalse(window.allow("1.2.3.4"))
        clock.advance(60)
        self.assertTrue(window.allow("1.2.3.4"))

    def test_retry_after_counts_down(self):
        window, clock = make_window()
        for _ in range(3):
            window.allow("1.2.3.4")
        self.assertEqual(window.retry_after("1.2.3.4"), 60)
        clock.advance(45)
        self.assertEqual(window.retry_after("1.2.3.4"), 15)

    def test_retry_after_is_zero_when_allowed(self):
        window, _ = make_window()
        window.allow("1.2.3.4")
        self.assertEqual(window.retry_after("1.2.3.4"), 0)

    def test_the_key_store_is_bounded(self):
        clock = FakeClock()
        window = rate_limit.SlidingWindow(limit=1, window_seconds=60, clock=clock, max_keys=2)
        window.allow("a")
        window.allow("b")
        window.allow("c")
        self.assertEqual(len(window._hits), 2)
        self.assertNotIn("a", window._hits)


class ClientIpTests(unittest.TestCase):
    def test_first_forwarded_address_wins(self):
        self.assertEqual(rate_limit.client_ip("203.0.113.9, 10.0.0.1", "10.0.0.5"), "203.0.113.9")

    def test_falls_back_to_the_socket_address(self):
        self.assertEqual(rate_limit.client_ip("", "10.0.0.5"), "10.0.0.5")

    def test_blank_values_become_unknown(self):
        self.assertEqual(rate_limit.client_ip(None, None), "unknown")
        self.assertEqual(rate_limit.client_ip("  ,  ", ""), "unknown")


if __name__ == "__main__":
    unittest.main()
