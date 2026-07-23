# Libraries
from guizero import App, Text, TextBox, Box, PushButton, ListBox, Combo
import sqlite3
import sys

# Variables
current_data = {}
base_width = 2560
base_height = 1440

# Database link
database = sqlite3.connect("monthly_payments.db")
cursor = database.cursor()

# Functions
def scale_widget(widget, scale):
    # Scale width
    if hasattr(widget, "width") and isinstance(widget.width, int):
        widget.width = int(widget.width * scale)

    # Scale height
    if hasattr(widget, "height") and isinstance(widget.height, int):
        widget.height = int(widget.height * scale)

    # Scale text size
    if hasattr(widget, "text_size") and widget.text_size is not None:
        widget.text_size = max(10, int(widget.text_size * scale))

    menu_bar.height = max(40, int(40 * scale))


def get_scale_factor(app):
    screen_width = app.tk.winfo_screenwidth()
    screen_height = app.tk.winfo_screenheight()

    scale_x = screen_width / base_width
    scale_y = screen_height / base_height

    return min(scale_x, scale_y)

def quit_app():
    database.close()
    sys.exit()

def create_database():
    create_table_query = """
    CREATE TABLE IF NOT EXISTS Payments (
        ID INTEGER,
        Name TEXT NOT NULL,
        Amount REAL NOT NULL,
        Time TEXT NOT NULL,
        Date TEXT NOT NULL,
        PRIMARY KEY("ID" AUTOINCREMENT)
    );
    """
    cursor.execute(create_table_query)
    database.commit()

def add_to_db():
    name_data = name_textbox.value
    amount_data = amount_textbox.value
    time_period = length_of_time.value
    date_due = date_textbox.value
    data = [name_data, amount_data, time_period, date_due]
    if name_data == "" or amount_data == "":
        pass
    else:
        cursor.execute("INSERT INTO Payments (Name, Amount, Time, Date) VALUES (?, ?, ?, ?)", data)
        database.commit()
        name_textbox.clear()
        amount_textbox.clear()
        date_textbox.clear()
        load_payments()

def update_total_prices():
    cursor.execute("SELECT * FROM Payments")
    payments = cursor.fetchall()
    total = 0
    for item in payments:
        if item[3] == "Per day":
            amount = (float(item[2]) * 365) / 12
        elif item[3] == "Per week":
            amount = float(item[2]) * 4
        elif item[3] == "Per fortnight":
            amount = float(item[2]) * 2
        elif item[3] == "Per month":
            amount = float(item[2])
        elif item[3] == "Per year":
            amount = float(item[2]) / 12
        total += amount
    total = round(total, 2)
    per_year_total = total * 12
    per_year_total = round(per_year_total, 2)
    tot_per_month.value = "£{}".format(total)
    tot_per_year.value = "£{}".format(per_year_total)

def extract_day(date_text):
    try:
        return int("".join(filter(str.isdigit, date_text)))
    except ValueError:
        return 99


def load_payments():
    payment_list.clear()
    current_data.clear()
    cursor.execute("SELECT * FROM Payments")
    payments = cursor.fetchall()
    payments.sort(key=lambda row: extract_day(row[4]))
    for row in payments:
        index = int(row[0])
        display_row = (
            f"{row[1]} - £{row[2]} {row[3]} due on the {row[4]}"
        )
        payment_list.append(display_row)
        current_data[display_row] = index
    update_total_prices()

def remove_payment():
    selected = payment_list.value
    if selected == None:
        pass
    else:
        payment_list.remove(selected)
        index = current_data[selected]
        cursor.execute("DELETE FROM Payments WHERE ID = ?", (index,))
        database.commit()
        update_total_prices()

def calculate_remaining_money():
    monthly_salary = int(salary_input.value)
    yearly_salary = int(salary_input.value) * 12
    salary_input.clear()
    monthly_expenses = float(tot_per_month.value[1:])
    yearly_expenses = float(tot_per_year.value[1:])
    monthly_text.value = "£{}/£{}".format(str(monthly_salary - monthly_expenses)[:6], monthly_salary)
    yearly_text.value = "£{}/£{}".format(str(yearly_salary - yearly_expenses)[:7], yearly_salary)

# App
app = App(title = "Monthly payment calculator")

# Widgets
menu_bar = Box(app, align = "top", border = True, width = "fill", height = 40)
menu_bar.bg = "#dcdcdc"
quit_button_1 = PushButton(menu_bar, align = "right", text = "Quit", command = quit_app)
remove_payments = PushButton(menu_bar, align = "left", text = "Remove Payment", command = remove_payment)
salary_text = Text(menu_bar, align = "left", text = "Input your monthly salary:", size = 30)
salary_input = TextBox(menu_bar, align = "left", width = 50)
mini_gap1 = Box(menu_bar, align = "left", width = 10)
salary_button = PushButton(menu_bar, align = "left", text = "Submit salary", command = calculate_remaining_money)
mini_gap2 = Box(menu_bar, align = "left", width = 10)
monthly_text = Text(menu_bar, align = "left", text = "", size = 30)
mini_gap3 = Box(menu_bar, align = "left", width = 20)
yearly_text = Text(menu_bar, align = "left", text = "", size = 30)
input_container = Box(app, align = "left", height = "fill", width = 350, border = True)
input_container.bg = "#dcdcdc"
gap1 = Box(input_container, height = 60, width = 5)
name_text = Text(input_container, text = "Name:", size = 50)
name_textbox = TextBox(input_container, width = 50)
name_textbox.bg = "white"
gap2 = Box(input_container, height = 60, width = 5)
amount_text = Text(input_container, text = "Amount:", size = 50)
amount_textbox = TextBox(input_container, width = 50)
amount_textbox.bg = "white"
gap3 = Box(input_container, height = 60, width = 5)
date_text = Text(input_container, text = "Date due:", size = 50)
date_textbox = TextBox(input_container, width = 50)
date_textbox.bg = "white"
gap4 = Box(input_container, height = 60, width = 5)
length_of_time = Combo(input_container, options = ["Per day", "Per week", "Per fortnight", "Per month", "Per year"])
length_of_time.text_size = 40
length_of_time.bg = "white"
gap5 = Box(input_container, height = 60, width = 5)
per_month_text = Text(input_container, text = "Total per month:", size = 30)
tot_per_month = Text(input_container, text = "£0", size = 50)
gap6 = Box(input_container, height = 60, width = 5)
per_year_text = Text(input_container, text = "Total per year:", size = 30)
tot_per_year = Text(input_container, text = "£0", size = 50)
gap7 = Box(input_container, height = 60, width = 5)
add_button = PushButton(input_container, text = "Save info", command = add_to_db)
add_button.text_size = 40
add_button.bg = "white"
payment_list = ListBox(app, width = "fill", height = "fill", scrollbar = True, items = [])
payment_list.text_size = 25

# Screen scaling
scale = get_scale_factor(app)

widgets_to_scale = [
    menu_bar,
    quit_button_1,
    remove_payments,
    input_container,
    name_text,
    name_textbox,
    amount_text,
    amount_textbox,
    date_text,
    date_textbox,
    length_of_time,
    per_month_text,
    tot_per_month,
    per_year_text,
    tot_per_year,
    add_button,
    payment_list,
    gap1,
    gap2,
    gap3,
    gap4,
    gap5,
    gap6,
    gap7,
    salary_text,
    salary_input,
    salary_button,
    mini_gap1,
    mini_gap2,
    mini_gap3,
    monthly_text,
    yearly_text,
]

for widget in widgets_to_scale:
    scale_widget(widget, scale)

# Runtime functions
create_database()
load_payments()
app.display()