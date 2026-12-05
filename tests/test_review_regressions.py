"""Regression tests for review findings 1-4. They are expected to FAIL on 0.8.3
and document the current behaviour; no fixes are included in this branch."""
import json
import threading
import time
import unittest
from unittest.mock import Mock, patch

from test_setup import SetupTests as _SetupBase
from test_client import client as client_module


class RefreshFailureTests(_SetupBase):
    async def test_1_refresh_failure_keeps_cached_readings(self):
        """A 429/5xx in client.refresh must not make every sensor unavailable."""
        self.entry.data['auto_refresh'] = True
        self.client.refresh = Mock(side_effect=self.network_error('HTTP 429'))
        await self.module.async_setup_entry(self.hass, self.entry)  # must not raise UpdateFailed

    async def test_2_first_load_does_not_probe_the_vehicle(self):
        """The initial setup should use cached data only (refresh can poll up to 75 s)."""
        self.entry.data['auto_refresh'] = True
        self.client.refresh = Mock(return_value={'health': 'OK', 'location': 'OK', 'position': None})
        await self.module.async_setup_entry(self.hass, self.entry)
        self.client.refresh.assert_not_called()


class ControlTokenExpiryTests(unittest.TestCase):
    def make_client(self):
        return client_module.OnStarClient('test-user', 'test-password', 'test-secret', 'test-device')

    def test_3_token_expiring_mid_polling_does_not_fail_the_command(self):
        """GET polling is safe to retry: a 401 should trigger login and continue."""
        c = self.make_client()
        c._token, c._expires = 'old-token', time.monotonic() + 1000
        def request(path, **kwargs):
            if kwargs.get('method') == 'POST':
                return 202, '{"requestId":"test-request"}'
            if kwargs.get('token') == 'old-token':
                return 401, ''
            return 200, json.dumps({'status': 'SUCCESS'})
        c._request = Mock(side_effect=request)
        def relogin():
            c._token, c._expires = 'new-token', time.monotonic() + 1000
            return {}
        c.login = Mock(side_effect=relogin)
        self.assertEqual(c.control('test-vin', 'lock'), 'SUCCESS')
        self.assertEqual(sum(call.kwargs.get('method') == 'POST' for call in c._request.call_args_list), 1)


class LoginRaceTests(unittest.TestCase):
    def test_4_concurrent_logins_are_serialized(self):
        """Coordinator and buttons share _token/_expires from different executor threads."""
        c = client_module.OnStarClient('test-user', 'test-password', 'test-secret', 'test-device')
        active, peak, guard = [0], [0], threading.Lock()
        def request(path, *args, **kwargs):
            with guard:
                active[0] += 1
                peak[0] = max(peak[0], active[0])
            time.sleep(0.2)
            with guard:
                active[0] -= 1
            return 200, json.dumps({'access_token': 't', 'scope': 'onstar', 'expires_in': 1800})
        c._request = Mock(side_effect=request)
        threads = [threading.Thread(target=c.login) for _ in range(3)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        self.assertEqual(peak[0], 1)


if __name__ == '__main__':
    unittest.main()
