# FinanceTrack - Your Simplified Personal Finance Manager

## Overview

FinanceTrack is a simple and intuitive web application designed to help you manage your personal finances. With it, you can record your income and expenses, view your current balance, and gain quick insights into your spending distribution through charts. The goal is to provide an accessible tool to track your financial health in a clear and organized manner.

## Key Features

* **Login and Authentication:** Basic login system to protect your data (test credentials: `teste@email.com` / `senha123`).
* **Add Income:** Record your income sources, such as salary, freelance work, etc., with amount, category, date, and description.
* **Add Expenses:** Track your expenses across various categories, such as food, transportation, leisure, etc., with amount, category, date, and description.
* **View Current Balance:** See a summary of your balance, automatically calculated based on recorded income and expenses.
* **Charts:**
    * **Income Distribution by Category:** Pie chart showing the proportion of each category in your total income.
    * **Expense Distribution by Category:** Pie chart illustrating how your expenses are distributed among different categories.
    * **Monthly Balance Evolution (Optional):** Line chart showing the trend of your balance over time.
* **Filters by Month and Year (Optional):** Apply filters to analyze your financial data for specific periods.
* **View Latest Transactions:** A quick overview of your most recent financial activities directly on the main page.

## How to Use

1.  **Prerequisites:** Ensure you have Python installed on your system, along with the Flask, pandas, and matplotlib libraries. You can install them using pip:
    ```bash
    pip install Flask pandas matplotlib
    ```
2.  **Run the Application:** Navigate to the project directory in your terminal (Git Bash, CMD, etc.) and run the `main.py` file:
    ```bash
    python main.py
    ```
3.  **Access in Browser:** Open your web browser and go to the address `http://127.0.0.1:5000/`.
4.  **Login:** Use the test credentials:
    * **Email:** `teste@email.com`
    * **Password:** `senha123`
5.  **Navigation:** Use the links in the navigation bar to access the different sections of the application.
6.  **Record Transactions:** On the "Add Income" and "Add Expense" pages, fill out the forms with the transaction details and click "Save".
7.  **View:** Check your balance on the "Current Balance" page and view the charts on the "Charts" page. If implemented, use the filters to analyze specific periods. The latest transactions are displayed on the main page.
8.  **Logout:** Click "Logout" to end the session.
