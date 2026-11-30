
import streamlit as st
import pandas as pd
import database
from datetime import date

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Daily Expense Tracker",
    page_icon="💰",
    layout="wide"
)

database.create_table()

# --------------------------------
# LOAD EXPENSE DATA
# --------------------------------

def load_expenses():

    expenses = database.get_expenses()

    data = pd.DataFrame(
        expenses,
        columns=[
            "ID",
            "Name",
            "Amount",
            "Category",
            "Date",
            "Description"
        ]
    )

    if not data.empty:
        data["Date"] = pd.to_datetime(data["Date"])

    return data


df = load_expenses()

# --------------------------------
# SIDEBAR NAVIGATION
# --------------------------------

st.sidebar.title("💰 Expense Tracker")
st.sidebar.caption("Manage your money smartly")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Expense",
        "Manage Expenses",
        "Budget",
        "Reports & Analytics"
    ]
)

st.sidebar.divider()
st.sidebar.info("Personal Expense Management System")

# --------------------------------
# DASHBOARD
# --------------------------------

if page == "Dashboard":

    st.title("📊 Dashboard")
    st.caption("Your financial overview")

    today = date.today()
    current_month = today.strftime("%Y-%m")

    if not df.empty:

        total_expenses = df["Amount"].sum()

        today_total = df[
            df["Date"].dt.date == today
        ]["Amount"].sum()

        month_df = df[
            df["Date"].dt.strftime("%Y-%m") == current_month
        ]

        monthly_total = month_df["Amount"].sum()

    else:

        total_expenses = 0
        today_total = 0
        monthly_total = 0

    budget = database.get_monthly_budget(current_month)
    remaining = budget - monthly_total

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Expenses",
        f"₹{total_expenses:,.2f}"
    )

    col2.metric(
        "Today's Expenses",
        f"₹{today_total:,.2f}"
    )

    col3.metric(
        "This Month",
        f"₹{monthly_total:,.2f}"
    )

    col4.metric(
        "Remaining Budget",
        f"₹{remaining:,.2f}" if budget > 0 else "Not Set"
    )

    st.divider()

    st.subheader("Recent Expenses")

    if not df.empty:

        st.dataframe(
            df.sort_values(
                "Date",
                ascending=False
            ).head(10),
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No expenses added yet.")

    if budget > 0:

        st.subheader("Monthly Budget Progress")

        st.progress(
            min(max(monthly_total / budget, 0), 1)
        )

        if remaining < 0:
            st.error("You have exceeded your monthly budget!")
        else:
            st.success(
                f"You have ₹{remaining:,.2f} remaining."
            )

# --------------------------------
# ADD EXPENSE
# --------------------------------

elif page == "Add Expense":

    st.title("➕ Add New Expense")
    st.write("Enter your expense details below.")

    with st.form("add_expense_form"):

        expense_name = st.text_input("Expense Name")

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.0,
            step=1.0
        )

        category = st.selectbox(
            "Category",
            [
                "Food",
                "Travel",
                "Shopping",
                "Bills",
                "Education",
                "Health",
                "Entertainment",
                "Other"
            ]
        )

        expense_date = st.date_input(
            "Expense Date",
            value=date.today()
        )

        description = st.text_area("Description")

        submitted = st.form_submit_button("Save Expense")

        if submitted:

            if expense_name.strip() and amount > 0:

                database.add_expense(
                    expense_name.strip(),
                    amount,
                    category,
                    str(expense_date),
                    description
                )

                st.success("Expense saved successfully!")
                st.rerun()

            else:
                st.error("Enter an expense name and valid amount.")

# --------------------------------
# MANAGE EXPENSES
# --------------------------------

elif page == "Manage Expenses":

    st.title("📝 Manage Expenses")

    if not df.empty:

        # SEARCH

        st.subheader("🔍 Search Expenses")

        search_name = st.text_input(
            "Enter expense name",
            key="manage_search"
        )

        filtered_df = df.copy()

        if search_name.strip():

            filtered_df = filtered_df[
                filtered_df["Name"].str.contains(
                    search_name,
                    case=False,
                    na=False
                )
            ]

        # CATEGORY FILTER

        st.subheader("Filter Expenses")

        categories = ["All"] + sorted(
            df["Category"].unique().tolist()
        )

        selected_category = st.selectbox(
            "Select Category",
            categories
        )

        if selected_category != "All":

            filtered_df = filtered_df[
                filtered_df["Category"] == selected_category
            ]

        # DATE FILTER

        min_date = df["Date"].min().date()
        max_date = df["Date"].max().date()

        date_range = st.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            key="manage_date_range"
        )

        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

            start_date, end_date = date_range

            filtered_df = filtered_df[
                (filtered_df["Date"].dt.date >= start_date) &
                (filtered_df["Date"].dt.date <= end_date)
            ]

        st.subheader("Expense Records")

        st.dataframe(
            filtered_df,
            width="stretch",
            hide_index=True
        )

        st.metric(
            "Filtered Expense Total",
            f"₹{filtered_df['Amount'].sum():,.2f}"
        )

        # CSV DOWNLOAD

        st.subheader("📥 Download Expenses")

        csv_data = filtered_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Filtered Expenses as CSV",
            data=csv_data,
            file_name="my_expenses.csv",
            mime="text/csv"
        )

        st.divider()

        # EDIT EXPENSE

        st.subheader("✏️ Edit Expense")

        expense_ids = df["ID"].tolist()

        selected_edit_id = st.selectbox(
            "Select Expense ID to Edit",
            expense_ids,
            key="edit_expense_id"
        )

        selected_expense = df[
            df["ID"] == selected_edit_id
        ].iloc[0]

        with st.form("edit_expense_form"):

            new_name = st.text_input(
                "Expense Name",
                value=str(selected_expense["Name"])
            )

            new_amount = st.number_input(
                "Amount (₹)",
                min_value=0.0,
                value=float(selected_expense["Amount"]),
                step=1.0
            )

            category_options = [
                "Food",
                "Travel",
                "Shopping",
                "Bills",
                "Education",
                "Health",
                "Entertainment",
                "Other"
            ]

            old_category = str(selected_expense["Category"])

            if old_category not in category_options:
                category_options.append(old_category)

            new_category = st.selectbox(
                "Category",
                category_options,
                index=category_options.index(old_category)
            )

            new_date = st.date_input(
                "Expense Date",
                value=selected_expense["Date"].date()
            )

            new_description = st.text_area(
                "Description",
                value=str(selected_expense["Description"] or "")
            )

            update_button = st.form_submit_button(
                "Update Expense"
            )

            if update_button:

                if new_name.strip() and new_amount > 0:

                    database.update_expense(
                        selected_edit_id,
                        new_name.strip(),
                        new_amount,
                        new_category,
                        str(new_date),
                        new_description
                    )

                    st.success("Expense updated successfully!")
                    st.rerun()

                else:
                    st.error("Enter a valid name and amount.")

        st.divider()

        # DELETE EXPENSE

        st.subheader("🗑️ Delete Expense")

        delete_id = st.selectbox(
            "Select Expense ID to Delete",
            expense_ids,
            key="delete_expense_id"
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this expense."
        )

        if st.button("Delete Selected Expense"):

            if confirm_delete:

                database.delete_expense(delete_id)

                st.success("Expense deleted successfully!")
                st.rerun()

            else:
                st.warning("Please confirm before deleting.")

    else:

        st.info("No expenses available. Add your first expense!")

# --------------------------------
# BUDGET MANAGEMENT
# --------------------------------

elif page == "Budget":

    st.title("💰 Monthly Budget Management")

    selected_month = st.date_input(
        "Choose Month",
        value=date.today().replace(day=1),
        key="budget_month"
    )

    month_key = selected_month.strftime("%Y-%m")

    saved_budget = database.get_monthly_budget(month_key)

    with st.form("budget_form"):

        new_budget = st.number_input(
            "Set Monthly Budget (₹)",
            min_value=0.0,
            value=float(saved_budget),
            step=500.0
        )

        save_budget = st.form_submit_button("Save Budget")

        if save_budget:

            if new_budget > 0:

                database.set_monthly_budget(
                    month_key,
                    new_budget
                )

                st.success("Monthly budget saved!")
                st.rerun()

            else:
                st.error("Enter a budget greater than zero.")

    # CALCULATE MONTHLY SPENDING

    if not df.empty:

        month_df = df[
            df["Date"].dt.strftime("%Y-%m") == month_key
        ]

        total_spent = month_df["Amount"].sum()

    else:
        total_spent = 0

    if saved_budget > 0:

        remaining = saved_budget - total_spent

        st.divider()
        st.subheader("Monthly Budget Report")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Monthly Budget",
            f"₹{saved_budget:,.2f}"
        )

        col2.metric(
            "Total Spent",
            f"₹{total_spent:,.2f}"
        )

        col3.metric(
            "Remaining Budget",
            f"₹{remaining:,.2f}"
        )

        st.progress(
            min(max(total_spent / saved_budget, 0), 1)
        )

        if remaining < 0:
            st.error("⚠️ You have exceeded your budget!")
        else:
            st.success("You are within your budget.")

    else:
        st.info("Set a monthly budget to view your report.")

# --------------------------------
# REPORTS AND ANALYTICS
# --------------------------------

elif page == "Reports & Analytics":

    st.title("📈 Reports & Analytics")

    if not df.empty:

        # CATEGORY ANALYSIS

        st.subheader("Category-wise Expenses")

        category_summary = df.groupby(
            "Category"
        )["Amount"].sum()

        st.bar_chart(category_summary)

        st.dataframe(
            category_summary,
            width="stretch"
        )

        st.divider()

        # DAILY ANALYSIS

        st.subheader("Daily Spending Analysis")

        daily_summary = df.groupby(
            df["Date"].dt.strftime("%Y-%m-%d")
        )["Amount"].sum()

        st.bar_chart(daily_summary)

        st.metric(
            "Average Daily Spending",
            f"₹{daily_summary.mean():,.2f}"
        )

        st.divider()

        # MONTHLY ANALYSIS

        st.subheader("Monthly Expense Analysis")

        monthly_summary = df.groupby(
            df["Date"].dt.strftime("%B %Y")
        )["Amount"].sum()

        st.bar_chart(monthly_summary)

        st.dataframe(
            monthly_summary,
            width="stretch"
        )

        st.divider()

        # SPENDING INSIGHTS

        st.subheader("💡 Spending Insights")

        highest_category = category_summary.idxmax()
        highest_amount = category_summary.max()

        col1, col2 = st.columns(2)

        col1.metric(
            "Highest Spending Category",
            highest_category
        )

        col2.metric(
            "Highest Category Amount",
            f"₹{highest_amount:,.2f}"
        )

        st.divider()

        # COMPLETE CSV REPORT

        csv_data = df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Complete Expense Report",
            data=csv_data,
            file_name="complete_expense_report.csv",
            mime="text/csv"
        )

    else:
        st.info("Add expenses to see reports and analytics.")

# --------------------------------
# FOOTER
# --------------------------------

st.sidebar.divider()
st.sidebar.caption("Daily Expense Tracker")
st.sidebar.caption("Developed using Python + Streamlit")
