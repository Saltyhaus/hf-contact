"""Mercury 1.9.27's optional encryption: HF Contact asks for clear sessions
(ENCRYPT OFF) and never sends or answers over an encrypted link -- amateur
traffic has to be plain text (Part 97.113)."""

import time
import unittest

from hf_contact.echo_service import EchoService
from hf_contact.session import ENCRYPTED, run_session
from tests.fake_air import FakeAir
from tests.test_echo_service import free_port_pair


class Encryption(unittest.TestCase):
    def setup_air(self, crypto):
        pa, pb = free_port_pair(), None
        while pb is None or abs(pb - pa) < 2:
            pb = free_port_pair()
        self.pa, self.pb = pa, pb
        self.air = FakeAir(pa, pb, crypto=crypto)
        self.events = []
        self.svc = EchoService({"mycall": "N0CALL", "host": "127.0.0.1", "port": pb},
                               progress=lambda k, v: self.events.append((k, v)))
        self.svc.start()
        end = time.time() + 5
        while not any(k == "svc-status" for k, _ in self.events) and time.time() < end:
            time.sleep(0.05)

    def tearDown(self):
        self.svc.stop()
        self.svc.join(15)

    def call(self):
        cfg = {"mycall": "K1ABC", "target": "N0CALL", "host": "127.0.0.1", "port": self.pa}
        return run_session(cfg, connect_timeout=15, idle_after=2, echo_timeout=20, echo=True)

    def test_asks_for_clear_sessions(self):
        self.setup_air("optional")
        r = self.call()
        self.assertIn("ENCRYPT OFF", self.air.a.lines)
        self.assertIn("ENCRYPT OFF", self.air.b.lines)
        self.assertEqual(r.error, "")
        self.assertTrue(r.echo_reply.startswith("ECHO K1ABC de N0CALL"), r.echo_reply)

    def test_older_mercury_answers_wrong_and_still_works(self):
        self.setup_air(None)
        r = self.call()
        self.assertEqual(r.error, "")
        self.assertTrue(r.echo_reply)

    def test_encrypted_link_hangs_up_before_sending(self):
        self.setup_air("required")          # ENCRYPT OFF is refused: every link is encrypted
        r = self.call()
        self.assertEqual(r.error, ENCRYPTED)
        self.assertFalse(r.linked)
        self.assertEqual(self.air.carried, 0)          # not one byte went over the air
        self.assertEqual(r.echo_reply, "")


if __name__ == "__main__":
    unittest.main()
