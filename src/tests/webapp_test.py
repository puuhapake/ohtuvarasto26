"""Regression tests for the warehouse web interface."""

import unittest

from src.webapp import create_app


class TestWarehouseWebApp(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def create_warehouse(self, name="Main", capacity="10"):
        return self.client.post(
            "/warehouses", data={"name": name, "capacity": capacity}, follow_redirects=True
        )

    def test_homepage_shows_empty_state_and_create_form(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"No warehouses yet", response.data)
        self.assertIn(b"Create a warehouse", response.data)

    def test_create_warehouse_and_list_balance(self):
        response = self.create_warehouse("Cold storage", "25")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Cold storage", response.data)
        self.assertIn(b"Balance (saldo): 0 / 25", response.data)

    def test_invalid_warehouse_is_not_created(self):
        response = self.create_warehouse("", "-3")

        self.assertIn(b"Warehouse name is required", response.data)
        self.assertEqual(self.app.extensions["warehouses"], [])

    def test_add_and_remove_items_updates_balance(self):
        self.create_warehouse()

        added = self.client.post("/warehouses/1/add", data={"amount": "7"}, follow_redirects=True)
        self.assertIn(b"Balance (saldo): 7 / 10", added.data)

        removed = self.client.post("/warehouses/1/remove", data={"amount": "2"}, follow_redirects=True)
        self.assertIn(b"Balance (saldo): 5 / 10", removed.data)

    def test_addition_is_limited_by_capacity_and_removal_by_balance(self):
        self.create_warehouse()
        self.client.post("/warehouses/1/add", data={"amount": "15"})
        self.assertEqual(self.app.extensions["warehouses"][0].stock.saldo, 10)

        self.client.post("/warehouses/1/remove", data={"amount": "15"})
        self.assertEqual(self.app.extensions["warehouses"][0].stock.saldo, 0)

    def test_invalid_item_amount_does_not_change_balance(self):
        self.create_warehouse()

        response = self.client.post(
            "/warehouses/1/add", data={"amount": "nan"}, follow_redirects=True
        )

        self.assertIn(b"Amount must be greater than zero", response.data)
        self.assertEqual(self.app.extensions["warehouses"][0].stock.saldo, 0)

    def test_unknown_warehouse_returns_not_found(self):
        response = self.client.post("/warehouses/99/add", data={"amount": "1"})

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
