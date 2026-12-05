"""Tests for station discovery by category."""

import unittest
from unittest.mock import patch

from aiohttp import web
from aiohttp.test_utils import TestServer

from pybraendstofpriser import Braendstofpriser


class StationCategoryTest(unittest.IsolatedAsyncioTestCase):
    """Test station discovery through the HTTP connector."""

    async def test_discovery_queries(self) -> None:
        requests = []

        async def handle(request: web.Request) -> web.Response:
            requests.append((request.path, dict(request.query)))
            return web.json_response([])

        app = web.Application()
        app.router.add_get("/v1/companies", handle)
        app.router.add_get("/v1/stations", handle)
        async with TestServer(app) as server:
            with patch(
                "pybraendstofpriser.conn.API_ENDPOINT", str(server.make_url("/v1"))
            ):
                client = Braendstofpriser("test-key")
                await client.list_companies()
                await client.list_stations(company_id=1)
                await client.list_companies(station_category="charging")
                await client.list_stations(
                    company_name="Test Operator", station_category="charging"
                )

        self.assertEqual(
            requests,
            [
                ("/v1/companies", {"station_category": "fuel"}),
                ("/v1/stations", {"company_id": "1", "station_category": "fuel"}),
                ("/v1/companies", {"station_category": "charging"}),
                (
                    "/v1/stations",
                    {"company_name": "Test Operator", "station_category": "charging"},
                ),
            ],
        )
