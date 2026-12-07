import io
import json
import unittest
from unittest.mock import patch

import server


class ServerTests(unittest.TestCase):
    def test_data_endpoint_returns_snapshot(self):
        handler = object.__new__(server.Handler)
        handler.path = '/api/data'
        handler.wfile = io.BytesIO()
        handler.send_response = lambda code: setattr(handler, 'status', code)
        handler.send_header = lambda *args: None
        handler.end_headers = lambda: None
        handler.send_error = lambda code, message: setattr(handler, 'status', code)
        handler.do_GET()
        data = json.loads(handler.wfile.getvalue())
        self.assertEqual(handler.status, 200)
        self.assertEqual(len(data['countries']), 15)
        self.assertTrue(data['observations'])

    def test_missing_snapshot_returns_503(self):
        handler = object.__new__(server.Handler)
        handler.path = '/api/data'
        handler.send_error = lambda code, message: setattr(handler, 'status', code)
        with patch.object(server.DATA.__class__, 'read_bytes', side_effect=OSError):
            handler.do_GET()
        self.assertEqual(handler.status, 503)
