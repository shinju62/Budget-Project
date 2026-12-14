import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW

import core


def build(app):
    """Create every widget, wire up the button, and return the main box.
    
    Widgets are local variables, and the handlers below are defined inside
    build() so they can see them(no global variables needed).
    """
    income_input = toga.NumberInput(step=0.01, min=0, style = Pack(flex=1))
    expenses_input = toga.NumberInput(step=0.01, min=1, style=Pack(flex=1))
    category_input = toga.TextInput(placeholder="Category", style=Pack(flex=1))
    goal_input = toga.NumberInput(step=1, min=0, style=Pack(flex=1))
    message_label = toga.Label("", style=Pack(margin_bottom=10))
    balance_label = toga.Label("Remaining Balance: $0.00",style=Pack(font_size=18, margin_bottom=10),)

    budgets_table = toga.Table(columns=["Income","Expenses","Category","Goal","Added"], data=[], style=Pack(flex=3))
    totals_table = toga.Table(columns=["Category","Total", "Count"], data=[], style=Pack(flex=1))

    def refresh():
        """Re-read everything from core and put it in the two tables."""
        budgets = core.lists_budgets()
        total_expenses = sum(budget.expenses for budget in budgets)
        if income_input.value is None:
            balance_label.text = "Remaining Balance: enter income"
        else:
            remaining_balance = float(income_input.value) - total_expenses
            balance_label.text = f"Remaining Balance: ${remaining_balance:,.2f}"

        budgets_table.data = [
            (
                f"${budget.income:,.2f}",
                f"${budget.expenses:,.2f}",
                budget.category,
                f"${budget.goal:,.2f}",
                budget.created_at
            )
            for budget in budgets
        ]

        totals_table.data = [
            (
                row["category"],
                f"${row['total']:,.2f}",
                row["count"]
            )
            for row in core.summary_by_category()

        ]

    def income_changed(widget, **kwargs):
        refresh()

    income_input.on_change = income_changed

    def add_expense(button):
        """Add an expense using the current income and goal values."""
        if income_input.value is None:
            message_label.text = "Please enter your income."
            return

        if expenses_input.value is None:
            message_label.text = "Please enter your expenses."
            return

        try:
            budget = core.add_item(
                float(income_input.value),
                float(expenses_input.value),
                int(goal_input.value or 0),
                category_input.value or "Uncategorized"
            )

        except (ValueError, TypeError) as error:
            message_label.text = str(error)
            return
        
        income_input.readonly = True
        goal_input.readonly = True
        message_label.text = f"Added expense for {budget.category} successfully!"
        expenses_input.value = None
        category_input.value = ""
        refresh()

    add_button = toga.Button(
        "Add Expense",
        on_press=add_expense,
        style=Pack(margin_left=5),
    )
    front_row = toga.Box(
        children=[
            income_input,
            expenses_input,
            category_input,
            goal_input,
            add_button,
        ],
        style=Pack(direction=ROW, margin_bottom=10),
    )

    main_box = toga.Box(
        children=[
            toga.Label(
                "Monthly Budget Tracker",
                style=Pack(margin_bottom=10),
            ),
            toga.Label("Set income and goal before adding expenses; they lock after the first expense."),
            front_row,
            message_label,
            balance_label,
            toga.Label("Budget Records"),
            budgets_table,
            toga.Label("Totals by Category"),
            totals_table,
        ],
        style=Pack(direction=COLUMN, margin=10),
    )

    core.init_db()
    refresh()
    return main_box


def main():
    return toga.App("Budget Tracker", "org.tech901.budgettracker", startup=build)

if __name__== "__main__":
    main().main_loop()


