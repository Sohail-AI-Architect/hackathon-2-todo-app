import os
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from cors_config import configure_cors


def client(**settings):
    app = FastAPI()
    with patch.dict(os.environ, settings, clear=True):
        configure_cors(app)
    return TestClient(app)


def preflight(api, origin, method="PATCH", headers="Authorization, Content-Type"):
    return api.options("/tasks/1/complete", headers={
        "Origin": origin,
        "Access-Control-Request-Method": method,
        "Access-Control-Request-Headers": headers,
    })


class CorsTests(unittest.TestCase):
    def test_production(self):
        api = client(ENVIRONMENT="production")
        live = "https://hackathon-2-todo-app-six.vercel.app"
        response = preflight(api, live)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["access-control-allow-origin"], live)
        self.assertEqual(response.headers["access-control-allow-credentials"], "true")
        for origin in [live + ".example.org", "null", "http://localhost:3000"]:
            blocked = preflight(api, origin)
            self.assertEqual(blocked.status_code, 400)
            self.assertNotIn("access-control-allow-origin", blocked.headers)
        self.assertEqual(preflight(api, live, method="TRACE").status_code, 400)
        self.assertEqual(preflight(api, live, headers="X-Other").status_code, 400)

    def test_development_and_overrides(self):
        local = "http://localhost:3000"
        self.assertEqual(preflight(client(ENVIRONMENT="development"), local).status_code, 200)
        api = client(CORS_ORIGINS="https://one.example, https://two.example/")
        self.assertEqual(preflight(api, "https://two.example").status_code, 200)
        self.assertEqual(preflight(api, local).status_code, 400)
        self.assertEqual(preflight(client(CORS_ORIGINS=""), local).status_code, 400)
        for bad in ["*", "https://*.example", "https://app.example/path"]:
            with self.assertRaises(ValueError):
                client(CORS_ORIGINS=bad)
