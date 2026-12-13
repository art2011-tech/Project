import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from database import get_db
from telegram.ext import (
    ApplicationBuilder,
    filters,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    CallbackQueryHandler,
)

Server_URL = "http://127.0.0.1:5000"

keyboard = [
    [
        InlineKeyboardButton("Register 🔑", callback_data="register"),
        InlineKeyboardButton("Login 🔐", callback_data="login"),
    ],
]


keyboard2 = [
    [
        InlineKeyboardButton("Add Expense ➕", callback_data="add"),
    ],
    [
        InlineKeyboardButton("View Expenses 👁", callback_data="view"),
    ],
    [
        InlineKeyboardButton("Search Expense 🔎", callback_data="search"),
    ],
    [
        InlineKeyboardButton("Edit Expense ✍️", callback_data="edit"),
    ],
    [
        InlineKeyboardButton("Delete Expenses 🗑", callback_data="delete"),
    ],
    [
        InlineKeyboardButton("Logout 🚪", callback_data="logout"),
    ],
]


state="Register"

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global state, user, password, email,amount,category,expense_id

    if state == "Username":
        user = update.message.text

        connection, cursor=get_db()

        cursor.execute(
            "SELECT id FROM users WHERE username=%s", (user,))
        
        exists=cursor.fetchone()
        cursor.close()
        connection.close()

        if exists:
            await update.message.reply_text("This username already exists, please write another one")
            return
        await update.message.reply_text("Write your email: ")
        state = "Email"

    elif state == "Email":
        email = update.message.text

        connection, cursor=get_db()

        cursor.execute(
            "SELECT id FROM users WHERE email=%s", (email,))
        
        exists=cursor.fetchone()

        cursor.close()
        connection.close()

        if exists:
            await update.message.reply_text("This email is already in use, please use a different one")
            return
        await update.message.reply_text("Write your password: ")
        state = "Password"

    elif state == "Password":
        password = update.message.text

        if len(password) < 3:
            await update.message.reply_text("Password is too short")
            await update.message.reply_text("Please enter your password again")
            return

        if len(password) > 20:
            await update.message.reply_text("Password is too long")
            await update.message.reply_text("Please enter your password again")
            return

        response = requests.post(
            Server_URL + "/register",
            json={
                "username": user,
                "email": email,
                "password": password
            }
        )

        await update.message.reply_text(response.json()["message"])

        if response.status_code == 201:
            state = "Registered"

            await update.message.reply_text(
                "Your account has been created! Please log in to continue.",
                reply_markup=InlineKeyboardMarkup(keyboard)
                )
        else:
            state = "Username"
            await update.message.reply_text("Write your username again: ")

    elif state == "LoginUsername":
        user = update.message.text
        await update.message.reply_text("Write your password: ")
        state = "LoginPassword"

    elif state == "LoginPassword":
        password = update.message.text

        response = requests.post(
            Server_URL + "/login",
            json={
                "username": user,
                "password": password
            }
        )

        await update.message.reply_text(response.json()["message"])

        if response.status_code == 200:
            state = "LoggedIn"

            await update.message.reply_text(
                f"Welcome {user} to your Expense Tracker! Choose an option:",
                reply_markup=InlineKeyboardMarkup(keyboard2)
            )

        else:
            state = "LoginUsername"
            await update.message.reply_text("Write your username again: ")

    elif state == "ExpenseAmount":
        try:
            amount = int(update.message.text)
        except ValueError:
            await update.message.reply_text("Please enter a valid number.")
            return

        if amount <= 0:
            await update.message.reply_text("Amount must be positive.")
            return

        await update.message.reply_text("Enter the category: ")
        state = "ExpenseCategory"

    elif state == "ExpenseCategory":
        category = update.message.text

        response = requests.post(
            Server_URL + "/add",
            json={
                "username": user,
                "amount": amount,
                "category": category
            }
        )

        await update.message.reply_text(
            response.json()["message"],
            reply_markup=InlineKeyboardMarkup(keyboard2)
        )

        state = "LoggedIn"

    elif state == "SearchCategory":
        category = update.message.text

        response = requests.post(
            Server_URL + "/search",
            json={"username": user, "category": category}
        )

        expenses = response.json()

        text = "Search results:\n"

        for expense in expenses:
            text += f"ID: {expense[0]}, Amount: €{expense[1]}, Category: {expense[2]}\n"

        if not expenses:
            text = "No expenses found."

        await update.message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard2)
        )

        state = "LoggedIn"

    elif state == "EditID":
        expense_id = update.message.text

        if not expense_id.isdigit():
            await update.message.reply_text("Enter a valid ID.")
            return

        await update.message.reply_text("Enter the new amount: ")
        state = "EditAmount"

    elif state == "EditAmount":
        amount = update.message.text

        if not amount.isdigit() or int(amount) <= 0:
            await update.message.reply_text("Enter a positive number.")
            return

        response = requests.put(
            Server_URL + "/edit",
            json={
                "username": user,
                "id": int(expense_id),
                "amount": int(amount)
            }
        )

        await update.message.reply_text(
            response.json()["message"],
            reply_markup=InlineKeyboardMarkup(keyboard2)
        )

        state = "LoggedIn"

    elif state == "DeleteID":
        expense_id = update.message.text

        if not expense_id.isdigit():
            await update.message.reply_text("Enter a valid ID.")
            return

        response = requests.delete(
            Server_URL + "/delete",
            json={
                "username": user,
                "id": int(expense_id)
            }
        )

        await update.message.reply_text(
            response.json()["message"],
            reply_markup=InlineKeyboardMarkup(keyboard2)
        )

        state = "LoggedIn"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    hello_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "Welcome to your Expense Tracker!:",
        reply_markup=hello_markup,
    )


async def handle_inline_keyboards(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global email, state

    callback = update.callback_query
    await callback.answer()

    data = callback.data

    if data in ["add", "view", "search", "edit", "delete", "logout"]:

        if state not in ["LoggedIn","ExpenseAmount","ExpenseCategory","SearchCategory","EditID","EditAmount","DeleteID"]:

            await callback.message.reply_text("Please log in first.",
                                              reply_markup=InlineKeyboardMarkup(keyboard))
                

            return

    if data == "register":
        await callback.message.reply_text("Write your username: ")
        state="Username"
        

    elif data == "login":
        await callback.message.reply_text("Write your username: ")
        state = "LoginUsername"

    elif data == "add":
        await callback.message.reply_text("Enter the amount: ")
        state = "ExpenseAmount"

    elif data == "view":
        response = requests.post(
            Server_URL + "/view",
            json={"username": user}
        )

        expenses = response.json()

        text = "Your expenses:\n"

        for expense in expenses:
            text += f"ID: {expense[0]}, Amount: €{expense[1]}, Category: {expense[2]}\n"

        if not expenses:
            text = "No expenses found."

        await callback.message.reply_text(text)
        state="LoggedIn"

    elif data == "search":
        await callback.message.reply_text("Enter the category: ")
        state = "SearchCategory"

    elif data == "edit":
        await callback.message.reply_text("Enter the expense ID: ")
        state = "EditID"

    elif data == "delete":
        await callback.message.reply_text("Enter the expense ID: ")
        state = "DeleteID"

    elif data == "logout":
        state = "LoggedOut"
        await callback.message.reply_text(
            "You have been successfully logged out!",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

app = ApplicationBuilder().token("8826876016:AAGjpMufvAKgt3mhx3XZisyQ9dS4yM47lGg").build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(handle_inline_keyboards))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,message_handler))


app.run_polling()