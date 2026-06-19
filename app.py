from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

DB_PATH = Path(__file__).with_name("database.db")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db_connection()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            year TEXT NOT NULL,
            make TEXT NOT NULL,
            model TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS estimates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            vehicle_id INTEGER NOT NULL,
            repair_description TEXT NOT NULL,
            labor_hours REAL NOT NULL,
            labor_rate REAL NOT NULL,
            extra_costs REAL NOT NULL,
            extra_cost_notes TEXT,
            tax_rate REAL NOT NULL,
            parts_total REAL NOT NULL,
            labor_total REAL NOT NULL,
            subtotal REAL NOT NULL,
            tax_amount REAL NOT NULL,
            total REAL NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
            FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS parts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            estimate_id INTEGER NOT NULL,
            part_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            part_cost REAL NOT NULL,
            line_total REAL NOT NULL,
            FOREIGN KEY (estimate_id) REFERENCES estimates(id) ON DELETE CASCADE
        );
        """
    )
    conn.commit()
    conn.close()


@app.context_processor
def utility_processor():
    def money(value):
        try:
            return "${:,.2f}".format(float(value))
        except (TypeError, ValueError):
            return "$0.00"

    return dict(money=money)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/create", methods=["GET", "POST"])
def create_estimate():
    if request.method == "POST":
        customer_name = request.form.get("customer_name", "").strip()
        phone = request.form.get("phone", "").strip()
        vehicle_year = request.form.get("vehicle_year", "").strip()
        vehicle_make = request.form.get("vehicle_make", "").strip()
        vehicle_model = request.form.get("vehicle_model", "").strip()
        repair_description = request.form.get("repair_description", "").strip()
        extra_cost_notes = request.form.get("extra_cost_notes", "").strip()

        try:
            labor_hours = float(request.form.get("labor_hours", 0) or 0)
            labor_rate = float(request.form.get("labor_rate", 0) or 0)
            extra_costs = float(request.form.get("extra_costs", 0) or 0)
            tax_rate_percent = float(request.form.get("tax_rate", 0) or 0)
        except ValueError:
            flash("Please enter valid numbers for labor, extra costs, and tax rate.", "error")
            return redirect(url_for("create_estimate"))

        part_names = request.form.getlist("part_name[]")
        quantities = request.form.getlist("quantity[]")
        part_costs = request.form.getlist("part_cost[]")

        parts = []
        parts_total = 0.0

        for name, qty, cost in zip(part_names, quantities, part_costs):
            name = name.strip()
            if not name:
                continue

            try:
                quantity = int(qty or 0)
                part_cost = float(cost or 0)
            except ValueError:
                flash("Please enter valid numbers for part quantity and cost.", "error")
                return redirect(url_for("create_estimate"))

            if quantity <= 0 or part_cost < 0:
                flash("Part quantity must be greater than 0 and cost cannot be negative.", "error")
                return redirect(url_for("create_estimate"))

            line_total = quantity * part_cost
            parts_total += line_total
            parts.append((name, quantity, part_cost, line_total))

        if not customer_name or not phone or not vehicle_year or not vehicle_make or not vehicle_model or not repair_description:
            flash("Please fill out all required customer, vehicle, and repair fields.", "error")
            return redirect(url_for("create_estimate"))

        labor_total = labor_hours * labor_rate
        subtotal = parts_total + labor_total + extra_costs
        tax_rate_decimal = tax_rate_percent / 100
        tax_amount = subtotal * tax_rate_decimal
        total = subtotal + tax_amount
        created_at = datetime.now().strftime("%Y-%m-%d %I:%M %p")

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO customers (name, phone) VALUES (?, ?)",
            (customer_name, phone),
        )
        customer_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO vehicles (customer_id, year, make, model) VALUES (?, ?, ?, ?)",
            (customer_id, vehicle_year, vehicle_make, vehicle_model),
        )
        vehicle_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO estimates (
                customer_id, vehicle_id, repair_description,
                labor_hours, labor_rate, extra_costs, extra_cost_notes,
                tax_rate, parts_total, labor_total, subtotal, tax_amount, total, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                customer_id,
                vehicle_id,
                repair_description,
                labor_hours,
                labor_rate,
                extra_costs,
                extra_cost_notes,
                tax_rate_percent,
                parts_total,
                labor_total,
                subtotal,
                tax_amount,
                total,
                created_at,
            ),
        )
        estimate_id = cursor.lastrowid

        for part in parts:
            cursor.execute(
                """
                INSERT INTO parts (estimate_id, part_name, quantity, part_cost, line_total)
                VALUES (?, ?, ?, ?, ?)
                """,
                (estimate_id, part[0], part[1], part[2], part[3]),
            )

        conn.commit()
        conn.close()

        flash("Estimate created successfully.", "success")
        return redirect(url_for("view_estimate", estimate_id=estimate_id))

    return render_template("create_estimate.html")


@app.route("/estimates")
def estimates():
    conn = get_db_connection()
    rows = conn.execute(
        """
        SELECT
            estimates.id,
            estimates.created_at,
            estimates.total,
            customers.name AS customer_name,
            vehicles.year,
            vehicles.make,
            vehicles.model
        FROM estimates
        JOIN customers ON estimates.customer_id = customers.id
        JOIN vehicles ON estimates.vehicle_id = vehicles.id
        ORDER BY estimates.id DESC
        """
    ).fetchall()
    conn.close()
    return render_template("estimates.html", estimates=rows)


@app.route("/estimate/<int:estimate_id>")
def view_estimate(estimate_id):
    conn = get_db_connection()
    estimate = conn.execute(
        """
        SELECT
            estimates.*,
            customers.name AS customer_name,
            customers.phone,
            vehicles.year,
            vehicles.make,
            vehicles.model
        FROM estimates
        JOIN customers ON estimates.customer_id = customers.id
        JOIN vehicles ON estimates.vehicle_id = vehicles.id
        WHERE estimates.id = ?
        """,
        (estimate_id,),
    ).fetchone()

    parts = conn.execute(
        "SELECT * FROM parts WHERE estimate_id = ? ORDER BY id",
        (estimate_id,),
    ).fetchall()
    conn.close()

    if estimate is None:
        flash("Estimate not found.", "error")
        return redirect(url_for("estimates"))

    return render_template("view_estimate.html", estimate=estimate, parts=parts)


@app.route("/estimate/<int:estimate_id>/edit", methods=["GET", "POST"])
def edit_estimate(estimate_id):
    conn = get_db_connection()

    estimate = conn.execute(
        """
        SELECT
            estimates.*,
            customers.name AS customer_name,
            customers.phone,
            vehicles.year,
            vehicles.make,
            vehicles.model
        FROM estimates
        JOIN customers ON estimates.customer_id = customers.id
        JOIN vehicles ON estimates.vehicle_id = vehicles.id
        WHERE estimates.id = ?
        """,
        (estimate_id,),
    ).fetchone()

    if estimate is None:
        conn.close()
        flash("Estimate not found.", "error")
        return redirect(url_for("estimates"))

    parts_from_db = conn.execute(
        "SELECT * FROM parts WHERE estimate_id = ? ORDER BY id",
        (estimate_id,),
    ).fetchall()

    if request.method == "POST":
        customer_name = request.form.get("customer_name", "").strip()
        phone = request.form.get("phone", "").strip()
        vehicle_year = request.form.get("vehicle_year", "").strip()
        vehicle_make = request.form.get("vehicle_make", "").strip()
        vehicle_model = request.form.get("vehicle_model", "").strip()
        repair_description = request.form.get("repair_description", "").strip()
        extra_cost_notes = request.form.get("extra_cost_notes", "").strip()

        try:
            labor_hours = float(request.form.get("labor_hours", 0) or 0)
            labor_rate = float(request.form.get("labor_rate", 0) or 0)
            extra_costs = float(request.form.get("extra_costs", 0) or 0)
            tax_rate_percent = float(request.form.get("tax_rate", 0) or 0)
        except ValueError:
            conn.close()
            flash("Please enter valid numbers for labor, extra costs, and tax rate.", "error")
            return redirect(url_for("edit_estimate", estimate_id=estimate_id))

        part_names = request.form.getlist("part_name[]")
        quantities = request.form.getlist("quantity[]")
        part_costs = request.form.getlist("part_cost[]")

        updated_parts = []
        parts_total = 0.0

        for name, qty, cost in zip(part_names, quantities, part_costs):
            name = name.strip()

            if not name:
                continue

            try:
                quantity = int(qty or 0)
                part_cost = float(cost or 0)
            except ValueError:
                conn.close()
                flash("Please enter valid numbers for part quantity and cost.", "error")
                return redirect(url_for("edit_estimate", estimate_id=estimate_id))

            if quantity <= 0 or part_cost < 0:
                conn.close()
                flash("Part quantity must be greater than 0 and cost cannot be negative.", "error")
                return redirect(url_for("edit_estimate", estimate_id=estimate_id))

            line_total = quantity * part_cost
            parts_total += line_total
            updated_parts.append((name, quantity, part_cost, line_total))

        if not customer_name or not phone or not vehicle_year or not vehicle_make or not vehicle_model or not repair_description:
            conn.close()
            flash("Please fill out all required customer, vehicle, and repair fields.", "error")
            return redirect(url_for("edit_estimate", estimate_id=estimate_id))

        labor_total = labor_hours * labor_rate
        subtotal = parts_total + labor_total + extra_costs
        tax_rate_decimal = tax_rate_percent / 100
        tax_amount = subtotal * tax_rate_decimal
        total = subtotal + tax_amount

        cursor = conn.cursor()

        cursor.execute(
            "UPDATE customers SET name = ?, phone = ? WHERE id = ?",
            (customer_name, phone, estimate["customer_id"]),
        )

        cursor.execute(
            "UPDATE vehicles SET year = ?, make = ?, model = ? WHERE id = ?",
            (vehicle_year, vehicle_make, vehicle_model, estimate["vehicle_id"]),
        )

        cursor.execute(
            """
            UPDATE estimates
            SET repair_description = ?,
                labor_hours = ?,
                labor_rate = ?,
                extra_costs = ?,
                extra_cost_notes = ?,
                tax_rate = ?,
                parts_total = ?,
                labor_total = ?,
                subtotal = ?,
                tax_amount = ?,
                total = ?
            WHERE id = ?
            """,
            (
                repair_description,
                labor_hours,
                labor_rate,
                extra_costs,
                extra_cost_notes,
                tax_rate_percent,
                parts_total,
                labor_total,
                subtotal,
                tax_amount,
                total,
                estimate_id,
            ),
        )

        cursor.execute("DELETE FROM parts WHERE estimate_id = ?", (estimate_id,))

        for part in updated_parts:
            cursor.execute(
                """
                INSERT INTO parts (estimate_id, part_name, quantity, part_cost, line_total)
                VALUES (?, ?, ?, ?, ?)
                """,
                (estimate_id, part[0], part[1], part[2], part[3]),
            )

        conn.commit()
        conn.close()

        flash("Estimate updated successfully.", "success")
        return redirect(url_for("view_estimate", estimate_id=estimate_id))

    conn.close()
    return render_template("edit_estimate.html", estimate=estimate, parts=parts_from_db)


@app.route("/estimate/<int:estimate_id>/delete", methods=["POST"])
def delete_estimate(estimate_id):
    conn = get_db_connection()
    estimate = conn.execute(
        "SELECT customer_id FROM estimates WHERE id = ?",
        (estimate_id,),
    ).fetchone()

    if estimate is None:
        conn.close()
        flash("Estimate not found.", "error")
        return redirect(url_for("estimates"))

    conn.execute("DELETE FROM customers WHERE id = ?", (estimate["customer_id"],))
    conn.commit()
    conn.close()

    flash("Estimate deleted successfully.", "success")
    return redirect(url_for("estimates"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)