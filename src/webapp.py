"""Flask web interface for managing warehouses."""

from dataclasses import dataclass
import math

from flask import Flask, flash, redirect, render_template, request, url_for

try:
    from .varasto import Varasto
except ImportError:  # Support importing webapp directly from the src test path.
    from varasto import Varasto


@dataclass
class Warehouse:
    """A named warehouse with a fixed capacity and current balance."""

    id: int
    name: str
    stock: Varasto


def _positive_number(value, field_name):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a number.") from None
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"{field_name} must be greater than zero.")
    return number


def create_app():  # pylint: disable=too-many-statements
    """Create the Flask application."""
    application = Flask(__name__)
    application.config["SECRET_KEY"] = "local-warehouse-app"
    warehouses = []
    application.extensions["warehouses"] = warehouses

    @application.get("/")
    def index():
        return render_template("index.html", warehouses=warehouses)

    @application.post("/warehouses")
    def create_warehouse():  # pylint: disable=too-many-statements
        name = request.form.get("name", "").strip()
        if not name:
            flash("Warehouse name is required.", "error")
            return redirect(url_for("index"))
        try:
            capacity = _positive_number(
                request.form.get("capacity"), "Capacity"
            )
        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("index"))

        warehouse = Warehouse(
            len(warehouses) + 1, name, Varasto(capacity)
        )
        warehouses.append(warehouse)
        flash(f'Warehouse "{name}" created.', "success")
        return redirect(url_for("index"))

    @application.post("/warehouses/<int:warehouse_id>/add")
    def add_items(warehouse_id):  # pylint: disable=too-many-statements
        warehouse = _find_warehouse(warehouses, warehouse_id)
        if warehouse is None:
            return "Warehouse not found", 404
        try:
            amount = _positive_number(request.form.get("amount"), "Amount")
        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("index"))

        previous_balance = warehouse.stock.saldo
        warehouse.stock.lisaa_varastoon(amount)
        added = warehouse.stock.saldo - previous_balance
        if added < amount:
            flash(
                f"Added {added:g}; the warehouse is now full.", "success"
            )
        else:
            flash(f"Added {added:g} to {warehouse.name}.", "success")
        return redirect(url_for("index"))

    @application.post("/warehouses/<int:warehouse_id>/remove")
    def remove_items(warehouse_id):  # pylint: disable=too-many-statements
        warehouse = _find_warehouse(warehouses, warehouse_id)
        if warehouse is None:
            return "Warehouse not found", 404
        try:
            amount = _positive_number(request.form.get("amount"), "Amount")
        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("index"))

        removed = warehouse.stock.ota_varastosta(amount)
        flash(f"Removed {removed:g} from {warehouse.name}.", "success")
        return redirect(url_for("index"))

    return application


def _find_warehouse(warehouses, warehouse_id):
    return next((w for w in warehouses if w.id == warehouse_id), None)


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
