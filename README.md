# AI-Based Food Waste Management System

A beginner-friendly Streamlit web application prototype for Assignment #3.

## Features
- User registration and login
- Add food listings with quantity and expiry date/time
- AI surplus prediction using a Random Forest regression model trained on included demonstration data
- Discount or donation recommendations
- Browse and mark surplus food as claimed
- Food saved report with CSV download

## Run on Windows (VS Code)
1. Install Python 3.10 or newer and the VS Code Python extension.
2. Open this folder in VS Code.
3. Open Terminal > New Terminal.
4. Create a virtual environment: `py -m venv venv`
5. Activate it in PowerShell: `.\venv\Scripts\Activate.ps1`
   - If PowerShell blocks activation, run: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` then activate again.
6. Install packages: `python -m pip install -r requirements.txt`
7. Start the app: `python -m streamlit run app.py`
8. Open the local URL shown in the terminal (usually http://localhost:8501).

## Notes
This is an educational prototype. The included AI training examples are synthetic demonstration data, not real restaurant records. For a production system, use verified historical data, stronger password hashing, role-based permissions, and food-safety controls.
