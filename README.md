# Car Repair Estimate System

This is a Flask web app for creating car repair estimates. The system stores customer information, vehicle information, repair descriptions, parts, labor, extra costs, tax, and final totals.

# Features

- Home page
- Create repair estimate form
- Add multiple parts
- Calculate parts total, labor total, subtotal, tax, and final total
- Save estimates to SQLite database
- View and Edit saved estimates
- View a professional estimate breakdown
- Print estimate button
- Delete estimate button
- Edit estimate button

# Tools Used

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript

# How to Run

1. Open the project folder in VS Code.
2. Open the terminal.
3. Install Flask:

pip install -r requirements.txt

If that does not work, try:

python -m pip install flask

4. Run the program:

python app.py

5. Open this link in your browser:

http://127.0.0.1:5000

6. Stop the App

To stop the Flask server, go back to the terminal and press:

CTRL + C

# Example Use Case

A customer brings in a 2013 Lexus LFA (my dream car) with rear-end damage. The shop employee enters the customer's information, vehicle information, repair description, parts, labor hours, labor rate, extra costs, and tax rate. The system calculates the subtotal, tax, and final total, then displays a completed estimate.

# Formulas Explained

- Parts Total = Quantity × Part Cost
- Labor Total = Labor Hours × Labor Rate
- Subtotal = Parts Total + Labor Total + Extra Costs
- Tax Amount = Subtotal × Tax Rate
- Final Total = Subtotal + Tax Amount
