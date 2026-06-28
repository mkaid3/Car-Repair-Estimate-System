# Car Repair Estimate System

This is a Flask web application for creating professional car repair estimates. The system allows a repair shop to enter customer information, vehicle information, repair descriptions, parts, labor, extra costs, tax, and final totals. It also includes VIN decoding and AI-assisted tools to help create and review estimates faster.

# Features

- Home page with repair shop information
- Create repair estimate form
- Save customer name and phone number
- Save vehicle year, make, model, and VIN
- Automatic phone number formatting
- VIN decoder using the free NHTSA vPIC API
- Add multiple parts to an estimate
- AI repair description helper
- AI auto-fill estimate fields for parts, labor, tax, and extra costs
- Calculate parts total, labor total, subtotal, tax, and final total
- Save estimates to a SQLite database
- View saved estimates
- Edit and update existing estimates
- Show created date and last updated date
- AI estimate review assistant
- Print estimate button
- Delete estimate button

# Tools Used

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- OpenAI API
- NHTSA vPIC API

# How to Run

1. Open the project folder in VS Code.
2. Open the terminal.
3. Install the required packages:

pip install -r requirements.txt

If that does not work, try:

python -m pip install flask

or on Windows:

py -m pip install -r requirements.txt

4. Run the program:

python app.py

or:

py app.py

5. Open this link in your browser:

http://127.0.0.1:5000

6. Stop the App

To stop the Flask server, go back to the terminal and press:

CTRL + C

# Example Use Case

A customer brings in a vehicle with front-end damage. The shop employee enters the customer's information, vehicle information, repair description, parts, labor hours, labor rate, extra costs, and tax rate. The system calculates the subtotal, tax, and final total, then displays a completed repair estimate.

The user can also use the VIN decoder to auto-fill vehicle information, use AI to improve the repair description, use AI to auto-fill estimate fields, and use the AI estimate review assistant to review the final estimate before printing.

# Formulas Explained

- Parts Total = Quantity × Part Cost
- Labor Total = Labor Hours × Labor Rate
- Subtotal = Parts Total + Labor Total + Extra Costs
- Tax Amount = Subtotal × Tax Rate
- Final Total = Subtotal + Tax Amount

# AI Feature Note

The AI-generated parts, labor, prices, and review results are rough suggestions. They should be reviewed by the user before saving or approving the estimate. The AI tools do not guarantee exact OEM, aftermarket, dealer, or insurance pricing.

# Future Improvements

- Add user login for different repair shop employees
- Add customer search
- Export estimates as PDF files
- Add full shop address and invoice numbers
- Connect to a real repair pricing database for more accurate OEM and aftermarket part prices
- Add email support to send estimates to customers
