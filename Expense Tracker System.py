from datetime import datetime
import datetime
import mysql.connector
from tkcalendar import DateEntry
from tkinter import *
import tkinter.messagebox as mb
import tkinter.ttk as ttk
import atexit
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import os
import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter
import numpy as np

# Hardcoded User Credentials (for demonstration)
USER_ID = "admin"
PASSWORD = "123"

# Backgrounds and Fonts
en_fr_bg = 'Red'
bu_fr_bg = 'Tomato'
hlb_btn_bg = 'IndianRed'

lbl_font = ('Georgia', 13)
entry_font = 'Times 13 bold'
btn_font = ('Gill Sans MT', 13)

def admin_login():
    tk = Tk()
    tk.title("Admin Login")
    tk.geometry(f"{tk.winfo_screenwidth()}x{tk.winfo_screenheight()}")

    Label(tk, text='EXPENSE TRACKER', font=('Noto Sans CJK TC', 15, 'bold'), bg=hlb_btn_bg).pack(side=TOP, fill=X)

    user_id = StringVar()
    password = StringVar()

    Label(tk, text="User Identification:").pack(pady=10)
    Entry(tk, textvariable=user_id).pack(pady=5)

    Label(tk, text="Password:").pack(pady=10)
    Entry(tk, textvariable=password, show='*').pack(pady=5)

    def attempt_login():
        if validate_credentials(user_id.get(), password.get()):
            tk.destroy()
            admin_code()  # Call the admin code function
        else:
            mb.showerror("Login Failed", "Invalid User Identification or Password")

    Button(tk, text="Login", command=attempt_login, font=btn_font, width=30, bg=hlb_btn_bg).pack(pady=20)

def validate_credentials(user_id, password):
    return user_id == USER_ID and password == PASSWORD

# Function to run the Expense Tracker
def admin_code():
    def return_to_welcome():
        tk.destroy()  # Close the current window
        welcome_screen()  # Go back to the welcome screen

    # Connecting to the Database
    connector = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sch00l@",
        database="tracker"
    )
    cursor = connector.cursor()

    # Create the ExpenseTracker table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ExpenseTracker (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            Date DATETIME,
            Payee VARCHAR(100),
            Description VARCHAR(100),
            Amount FLOAT,
            ModeOfPayment VARCHAR(100)
        )
    ''')
    connector.commit()

    # Initializing the GUI window for Expense Tracker
    tk = Tk()
    tk.title('Expense Tracker')
    tk.geometry(f"{tk.winfo_screenwidth()}x{tk.winfo_screenheight()}")

    Label(tk, text='EXPENSE TRACKER', font=('Noto Sans CJK TC', 15, 'bold'), bg=hlb_btn_bg).pack(side=TOP, fill=X)

    # StringVar and DoubleVar variables
    
    desc = StringVar()
    amnt = DoubleVar()
    payee = StringVar()
    MoP = StringVar(value='Cash')

    # Frames
    en_fr = Frame(tk, bg=bu_fr_bg)
    en_fr.place(x=0, y=30, relheight=1.0, relwidth=0.25)

    bu_fr = Frame(tk, bg=bu_fr_bg)
    bu_fr.place(relx=0.25, rely=0.036, relwidth=0.75, relheight=0.15)

    tree_frame = Frame(tk)
    tree_frame.place(relx=0.25, rely=0.18, relwidth=0.75, relheight=0.74)

    search_fr = Frame(tk, bg=bu_fr_bg)
    search_fr.place(relx=0.25, rely=0.85, relwidth=0.75, relheight=0.15)


    # Data Entry Frame
    Label(en_fr, text='Date (M/DD/YY) :', font=lbl_font, bg=bu_fr_bg).place(x=10, y=50)
    date = DateEntry(en_fr, date=datetime.datetime.now().date(), font=entry_font)
    date.place(x=160, y=50)

    search_term = StringVar()
    search_criteria = StringVar(value='Payee')

    Label(search_fr, text="Search by:", bg=bu_fr_bg, font=lbl_font).place(x=110, y=40)

    criteria_dd = OptionMenu(search_fr, search_criteria, 'Payee', 'Description', 'Amount', 'Date')
    criteria_dd.place(x=230, y=40)

    search_entry = Entry(search_fr, width=30, textvariable=search_term, font=lbl_font)
    search_entry.place(x=325, y=40)


    Label(en_fr, text='Description :', font=lbl_font, bg=bu_fr_bg).place(x=10, y=230)
    Entry(en_fr, font=entry_font, width=31, textvariable=desc).place(x=10, y=260)

    Label(en_fr, text='Payee :', font=lbl_font, bg=bu_fr_bg).place(x=10, y=100)
    Entry(en_fr, font=entry_font, width=31, textvariable=payee).place(x=10, y=130)

    Label(en_fr, text='Amount :', font=lbl_font, bg=bu_fr_bg).place(x=10, y=180)
    Entry(en_fr, font=entry_font, width=14, textvariable=amnt).place(x=160, y=180)

    Label(en_fr, text='Mode of Payment:', font=lbl_font, bg=bu_fr_bg).place(x=10, y=310)
    dd1 = OptionMenu(en_fr, MoP, 'Cash', 'Cheque', 'Credit Card', 'Debit Card', 'Paytm', 'Google Pay', 'Razorpay')
    dd1.place(x=160, y=305)
    dd1.configure(width=10, font=entry_font)


    # Functions for Expense Tracker
    def expense_to_words_before_adding():
      
        if not date or not desc or not amnt or not payee or not MoP:
            mb.showerror('Incomplete data', 'The data is incomplete, meaning fill all the fields first!')
            return
        message = f'Your expense can be read like: \n"You paid {amnt.get()} to {payee.get()} for {desc.get()} on {date.get_date()} via {MoP.get()}"'
        add_question = mb.askyesno('Read your record like: ', f'{message}\n\nShould I add it to the database?')
        if add_question:
            add_another_expense()
        else:
            mb.showinfo('Ok', 'Please take your time to add this record')
    
    def list_all_expenses():
        table.delete(*table.get_children())
        cursor.execute('SELECT * FROM ExpenseTracker')
        data = cursor.fetchall()
        for values in data:
            table.insert('', END, values=values)

    def view_expense_details():
        if not table.selection():
            mb.showerror('No expense selected', 'Please select an expense from the table to view its details')
            return

        current_selected_expense = table.item(table.focus())
        values = current_selected_expense['values']

        expenditure_date = datetime.datetime.strptime(values[1], '%Y-%m-%d %H:%M:%S')
        date.set_date(expenditure_date.date())
        payee.set(values[2])
        desc.set(values[3])
        amnt.set(values[4])
        MoP.set(values[5])

    def clear_fields():
        desc.set('')
        payee.set('')
        amnt.set(0.0)
        MoP.set('Cash')
        date.set_date(datetime.datetime.now().date())
        table.selection_remove(*table.selection())

    def remove_expense():
        if not table.selection():
            mb.showerror('No record selected!', 'Please select a record to delete!')
            return

        current_selected_expense = table.item(table.focus())
        values_selected = current_selected_expense['values']

        surety = mb.askyesno('Are you sure?', f'Are you sure you want to delete the record of {values_selected[2]}?')

        if surety:
            cursor.execute('DELETE FROM ExpenseTracker WHERE ID=%s', (values_selected[0],))
            connector.commit()
            list_all_expenses()
            mb.showinfo('Record deleted successfully!', 'The record has been deleted successfully.')

    def search_expenses(term, criteria):
        table.delete(*table.get_children())
        query = f"SELECT * FROM ExpenseTracker WHERE {criteria} LIKE %s"
        cursor.execute(query, ('%' + term + '%',))
        data = cursor.fetchall()
        if not data:
            mb.showinfo('No Results', 'No expenses match your search criteria.')
        for values in data:
            table.insert('', END, values=values)

    def remove_all_expenses():
        surety = mb.askyesno('Are you sure?', 'Are you sure you want to delete all the expense items from the database?', icon='warning')
        if surety:
            cursor.execute('DELETE FROM ExpenseTracker')
            connector.commit()
            clear_fields()
            list_all_expenses()
            mb.showinfo('All Expenses deleted', 'All expenses were successfully deleted')
        else:
            mb.showinfo('Cancelled', 'The task was aborted and no expenses were deleted!')

    def add_another_expense():
        if not date.get() or not payee.get() or not desc.get() or not amnt.get() or not MoP.get():
            mb.showerror('Fields empty!', "Please fill all the fields before pressing the add button!")
            return

        try:
            cursor.execute(
                'INSERT INTO ExpenseTracker (Date, Payee, Description, Amount, ModeOfPayment) VALUES (%s, %s, %s, %s, %s)',
                (date.get_date(), payee.get(), desc.get(), amnt.get(), MoP.get())
            )
            connector.commit()
            clear_fields()
            list_all_expenses()
            mb.showinfo('Expense added', 'The expense has been added to the database.')
        except mysql.connector.Error as err:
            mb.showerror('Database Error', str(err))

    def edit_expense():
        if not table.selection():
            mb.showerror('No expense selected!', 'You have not selected any expense in the table for editing.')
            return

        view_expense_details()

        def edit_existing_expense():
            current_selected_expense = table.item(table.focus())
            contents = current_selected_expense['values']

            cursor.execute('UPDATE ExpenseTracker SET Date=%s, Payee=%s, Description=%s, Amount=%s, ModeOfPayment=%s WHERE ID=%s',
                           (date.get_date(), payee.get(), desc.get(), amnt.get(), MoP.get(), contents[0]))
            connector.commit()
            clear_fields()
            list_all_expenses()
            mb.showinfo('Data edited', 'The data has been updated in the database.')

        edit_btn = Button(en_fr, text='Edit expense', font=btn_font, width=30, bg=hlb_btn_bg, command=edit_existing_expense)
        edit_btn.place(x=10, y=395)

    def selected_expense_to_words():
        if not table.selection():
            mb.showerror('No expense selected!', 'Please select an expense from the table to read.')
            return

        current_selected_expense = table.item(table.focus())
        values = current_selected_expense['values']

        message = f'Your expense can be read like: \n"You paid {values[4]} to {values[2]} for {values[3]} on {values[1]} via {values[5]}."'
        mb.showinfo('Here\'s how to read your expense', message)

    def cleanup():
        cursor.close()
        connector.close()

    atexit.register(cleanup)

    # Buttons' Frame
    Button(en_fr, text='Add expense', command=add_another_expense, font=btn_font, width=30, bg=hlb_btn_bg).place(x=10, y=395)
    Button(en_fr, text='Clear Fields', font=btn_font, width=30, bg=hlb_btn_bg, command=clear_fields).place(x=10, y=450)
    Button(search_fr, text="Search", font=btn_font, command=lambda: search_expenses(search_term.get(), search_criteria.get()), width=30, bg=hlb_btn_bg).place(x=650, y=40)
    
    
    # Buttons' Frame
    Button(en_fr, text='Add expense', command=add_another_expense, font=btn_font, width=30, bg=hlb_btn_bg).place(x=10, y=395)
    Button(en_fr, text='Convert to words before adding', font=btn_font, width=30, bg=hlb_btn_bg, command=expense_to_words_before_adding).place(x=10, y=450)
    Button(bu_fr, text='Delete Expense', font=btn_font, width=25, bg=hlb_btn_bg, command=remove_expense).place(x=30, y=5)
    Button(bu_fr, text='Clear Fields in DataEntry Frame', font=btn_font, width=25, bg=hlb_btn_bg, command=clear_fields).place(x=335, y=5)
    Button(bu_fr, text='Delete All Expenses', font=btn_font, width=25, bg=hlb_btn_bg, command=remove_all_expenses).place(x=640, y=5)
    Button(bu_fr, text='View Selected Expense\'s Details', font=btn_font, width=25, bg=hlb_btn_bg, command=view_expense_details).place(x=30, y=65)
    Button(bu_fr, text='Edit Selected Expense', command=edit_expense, font=btn_font, width=25, bg=hlb_btn_bg).place(x=335, y=65)
    Button(bu_fr, text='Convert Expense to a sentence', font=btn_font, width=25, bg=hlb_btn_bg, command=selected_expense_to_words).place(x=640, y=65)

    
    # Return to welcome button
    Button(en_fr, text='Return', command=return_to_welcome,font=btn_font, width=30, bg=hlb_btn_bg).place(x=10, y=500)

    # Treeview Frame
    table = ttk.Treeview(tree_frame, selectmode=BROWSE, columns=('ID', 'Date', 'Payee', 'Description', 'Amount', 'Mode of Payment'))
    table.heading('ID', text='S No.', anchor=CENTER)
    table.heading('Date', text='Date', anchor=CENTER)
    table.heading('Payee', text='Payee', anchor=CENTER)
    table.heading('Description', text='Description', anchor=CENTER)
    table.heading('Amount', text='Amount', anchor=CENTER)
    table.heading('Mode of Payment', text='Mode of Payment', anchor=CENTER)

    table.column('#0', width=0, stretch=NO)
    table.column('#1', width=50, stretch=NO)
    table.column('#2', width=95, stretch=NO)
    table.column('#3', width=150, stretch=NO)
    table.column('#4', width=135, stretch=NO)
    table.column('#5', width=125, stretch=NO)

    table.pack(fill=BOTH, expand=True)

    list_all_expenses()

    # Start the Expense Tracker GUI
    tk.mainloop()

# Function to run the other code
def public_code():
    def return_to_welcome():
        tk.destroy()  # Close the current window
        welcome_screen()  # Go back to the welcome screen
    # Connecting to the Database
    connector = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sch00l@",
        database="tracker"
    )
    cursor = connector.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ExpenseTracker (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            Date DATETIME,
            Payee VARCHAR(100),
            Description VARCHAR(100),
            Amount FLOAT,
            ModeOfPayment VARCHAR(100)
        )
    ''')
    connector.commit()


    # Function to list all expenses
    def search_expenses(term, criteria):
        table.delete(*table.get_children())
        query = f"SELECT * FROM ExpenseTracker WHERE {criteria} LIKE %s"
        cursor.execute(query, ('%' + term + '%',))
        data = cursor.fetchall()
        if not data:
            mb.showinfo('No Results', 'No expenses match your search criteria.')
        for values in data:
            table.insert('', END, values=values)

    def list_all_expenses():
        table.delete(*table.get_children())
        cursor.execute('SELECT * FROM ExpenseTracker')
        data = cursor.fetchall()
        for values in data:
            table.insert('', END, values=values)

  

    def plot_expenses_by_category():
        """
        Plot a pie chart to show the expenses by category.

        Args:
            None

        Returns:
            None
        """
        cursor.execute('SELECT Payee, SUM(Amount) FROM ExpenseTracker GROUP BY Payee')
        data = cursor.fetchall()

        if not data:
            mb.showinfo("No Data", "No expenses to display in the graph.")
            return
        labels = []
        sizes = []
        for row in data:
            Payee, amount = row
            labels.append(Payee)
            sizes.append(amount)

        # Creating explode data
        explode = [0.1 if label == 'Cash' else 0.0 for label in labels]

        # Creating color parameters
        colors = ["orange", "cyan", "brown", "grey", "indigo", "beige"]

        # Wedge properties
        wedge_properties = {'linewidth': 1, 'edgecolor': "green"}

        # Creating autocpt arguments
        def func(pct, allvalues):
            absolute = int(pct / 100. * sum(allvalues))
            return "{:.1f}%\n({})".format(pct, absolute)

        try:
            # Creating plot
            fig, ax = plt.subplots(figsize=(10, 7))
            wedges, texts, autotexts = plt.pie(sizes, autopct=lambda pct: func(pct, sizes), explode=explode, labels=labels, shadow=True, colors=colors, startangle=90, wedgeprops=wedge_properties, textprops=dict(color="magenta"))

            # Adding legend
            ax.legend(wedges, labels, title="Payment", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1))

            plt.setp(autotexts, size=8, weight="bold")
            ax.set_title(" Payment")

            # show plot
            plt.show()
        except Exception as e:
            print(f"An error occurred: {e}")

    def export_to_pdf():
        cursor.execute('SELECT * FROM ExpenseTracker')
        data = cursor.fetchall()

        if not data:
            mb.showinfo("No Data", "No expenses to export.")
            return

        # Create a PDF file
        pdf_filename = "expenses.pdf"
        c = canvas.Canvas(pdf_filename, pagesize=letter)
        width, height = letter

        c.drawString(30, height - 40, "Expense Tracker History")
        c.drawString(30, height - 60, "ID | Date | Payee | Description | Amount | Mode of Payment")

        y_position = height - 80
        for row in data:
            c.drawString(30, y_position, f"{row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} | {row[5]}")
            y_position -= 20

        c.save()

        mb.showinfo("Exported to PDF", f"Expenses exported to {os.path.abspath(pdf_filename)}")


    # Initializing the GUI window
    tk = Tk()
    tk.title('Expense Tracker - View Only')
    tk.geometry(f"{tk.winfo_screenwidth()}x{tk.winfo_screenheight()}")

    Label(tk, text='EXPENSE TRACKER', font=('Noto Sans CJK TC', 15, 'bold'), bg=hlb_btn_bg).pack(side=TOP, fill=X)

    tree_frame = Frame(tk)
    tree_frame.place(relx=0.25, rely=0.26, relwidth=0.75, relheight=0.74)

    search_term = StringVar()
    search_criteria = StringVar(value='Payee')

    # Treeview Frame
    table = ttk.Treeview(tk, selectmode=BROWSE, columns=('ID', 'Date', 'Payee', 'Description', 'Amount', 'Mode of Payment'), show='headings')
    table.heading('ID', text='S No.', anchor=CENTER)
    table.heading('Date', text='Date', anchor=CENTER)
    table.heading('Payee', text='Payee', anchor=CENTER)
    table.heading('Description', text='Description', anchor=CENTER)
    table.heading('Amount', text='Amount', anchor=CENTER)
    table.heading('Mode of Payment', text='Mode of Payment', anchor=CENTER)

    table.column('ID', width=50, stretch=NO)
    table.column('Date', width=95, stretch=NO)
    table.column('Payee', width=150, stretch=NO)
    table.column('Description', width=135, stretch=NO)
    table.column('Amount', width=125, stretch=NO)
    table.column('Mode of Payment', width=125, stretch=NO)

    table.pack(fill=BOTH, expand=True)
 
    #search bar
    bu_fr = Frame(tk, bg=bu_fr_bg)
    bu_fr.place(relx=0, rely=0.85, relwidth=1.0, relheight=0.15)
    Label(bu_fr, text="Search by:", bg=bu_fr_bg, font=lbl_font).place(x=50,y=40)

    OptionMenu(bu_fr, search_criteria, 'Payee', 'Description', 'Amount', 'Date').place(x=150,y=40)

    Entry(bu_fr, textvariable=search_term, font=lbl_font, width=30).place(x=250,y=40)

       # Return to welcome button
    Button(bu_fr, text='Show Expenses Graph', font=btn_font, command=plot_expenses_by_category, width=20, bg=hlb_btn_bg).place(x=1170, y=40)
    Button(bu_fr, text='Return', command=return_to_welcome,font=btn_font, width=20, bg=hlb_btn_bg).place(x=970,y=40)
    Button(bu_fr, text='Export to PDF', command=export_to_pdf, font=btn_font, width=20, bg=hlb_btn_bg).place(x=770,y=40)
    Button(bu_fr, text="Search", font=btn_font, command=lambda: search_expenses(search_term.get(), search_criteria.get()), width=20, bg=hlb_btn_bg).place(x=570,y=40)
    
    # Load and display expenses
    list_all_expenses()

    # Finalizing the GUI window
    tk.mainloop()

    # Cleanup
    cursor.close()
    connector.close()


# Welcome Screen
def welcome_screen():
    # Create the main window for the selection
    tk = Tk()
    tk.title("Welcome")
    tk.geometry(f"{tk.winfo_screenwidth()}x{tk.winfo_screenheight()}")

    Label(tk, text='EXPENSE TRACKER', font=('Noto Sans CJK TC', 15, 'bold'), bg=hlb_btn_bg).pack(side=TOP, fill=X)

    # Welcome message
    welcome_label = Label(tk, text="Welcome! \nPlease select an option:", font=('Arial', 14))
    welcome_label.pack(pady=20)
    
    # Buttons to run different codes
    expense_button = Button(tk, text="Administrator", command=lambda: [tk.destroy(), admin_login()],  font=btn_font, width=30, bg=hlb_btn_bg)
    expense_button.pack(pady=10)

    other_button = Button(tk, text="Public", command=lambda: [tk.destroy(), public_code()],  font=btn_font, width=30, bg=hlb_btn_bg)
    other_button.pack(pady=10)

    # Start the main event loop
    tk.mainloop()

# Start the program
welcome_screen()
