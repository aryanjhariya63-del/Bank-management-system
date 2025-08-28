import mysql.connector
import random
from mysql.connector import Error

# Connect to the database
try:
    mydatabase = mysql.connector.connect(
        host="localhost",
        user="aryan",
        passwd="123",
        database="bankmgmt"
    )
    mycursor = mydatabase.cursor()
    mycursor.execute("""
        CREATE TABLE IF NOT EXISTS signup (
            username VARCHAR(30) PRIMARY KEY,
            password VARCHAR(30)
        )
    """)
    mycursor.execute("""
        CREATE TABLE IF NOT EXISTS acc (
            name VARCHAR(30),
            acc_no INT PRIMARY KEY,
            address VARCHAR(50),
            contact_no VARCHAR(15),
            total_balance INT
        )
    """)
except Error as e:
    print(f"Error connecting to database: {e}")
    exit()

# SIGN UP FUNCTION
def signup():
    username = input("USERNAME:\t")
    password = input("PASSWORD:\t")
    try:
        mycursor.execute("INSERT INTO signup (username, password) VALUES (%s, %s)", (username, password))
        mydatabase.commit()
        print("\t\t\t** Sign Up Successfully **")
        print("Now Please Login To Continue")
        login()
    except mysql.connector.IntegrityError:
        print("Username already exists! Please try again.")
        signup()

# LOGIN FUNCTION
def login():
    username = input("USERNAME:\t")
    password = input("PASSWORD:\t")
    mycursor.execute("SELECT * FROM signup WHERE username = %s AND password = %s", (username, password))
    if mycursor.fetchone():
        print("\t\t\t** Login Successfully **")
        main_menu()
    else:
        print("Wrong Username Or Password!!!")
        while True:
            choice = input("Press 1 to Try Again\nPress 2 to Exit: ")
            if choice == '1':
                login()
            elif choice == '2':
                exit()
            else:
                print("Invalid choice! Please try again.")

# MAIN MENU
def main_menu():
    while True:
        print("\nMAIN MENU:")
        print('1: Open New Account')
        print('2: Deposit Money')
        print('3: Withdraw Money')
        print('4: Balance Enquiry')
        print('5: Customer Details')
        print('6: Account Updation')
        print('7: Account Closure')
        print('8: Show All Data')
        print('9: Exit')
        choice = input("Enter your choice (1-9): ")
        if choice == '1':
            open_account()
        elif choice == '2':
            deposit()
        elif choice == '3':
            withdraw()
        elif choice == '4':
            balance_enquiry()
        elif choice == '5':
            customer_details()
        elif choice == '6':
            update_account()
        elif choice == '7':
            close_account()
        elif choice == '8':
            show_all_data()
        elif choice == '9':
            print("Thank you! Exiting...")
            break
        else:
            print("Invalid choice! Please try again.")

# TO OPEN NEW ACCOUNT
def open_account():
    name = input("Enter Your Full Name: ")
    if not name.replace(" ", "").isalpha():
        print("Invalid Name! Please use only alphabets.")
        return
    while True:
        acc_no = random.randint(100000, 999999)
        mycursor.execute("SELECT acc_no FROM acc WHERE acc_no = %s", (acc_no,))
        if not mycursor.fetchone():
            break
    address = input("Enter Your Address: ")
    contact_no = input("Enter Your 10-Digit Mobile Number: ")
    if not (contact_no.isdigit() and len(contact_no) == 10):
        print("Invalid Mobile Number! Please enter a 10-digit number.")
        return
    try:
        total_balance = int(input("Enter Initial Deposit Amount: "))
        if total_balance < 0:
            print("Initial deposit cannot be negative!")
            return
    except ValueError:
        print("Invalid Amount! Please enter a numeric value.")
        return
    sql = "INSERT INTO acc (name, acc_no, address, contact_no, total_balance) VALUES (%s, %s, %s, %s, %s)"
    mycursor.execute(sql, (name, acc_no, address, contact_no, total_balance))
    mydatabase.commit()
    print(f"\nAccount Opened Successfully! Your Account Number is: {acc_no}")

# TO DEPOSIT MONEY
def deposit():
    acc_no = input("Enter Your Account Number: ")
    try:
        amount = int(input("Enter Deposit Amount: "))
        if amount < 0:
            print("Deposit amount cannot be negative!")
            return
        mycursor.execute("SELECT * FROM acc WHERE acc_no = %s", (acc_no,))
        if not mycursor.fetchone():
            print("Invalid Account Number!")
            return
        mycursor.execute("UPDATE acc SET total_balance = total_balance + %s WHERE acc_no = %s", (amount, acc_no))
        mydatabase.commit()
        print("Amount Deposited Successfully!")
    except ValueError:
        print("Invalid Amount! Please enter a numeric value.")

# TO WITHDRAW MONEY
def withdraw():
    acc_no = input("Enter Your Account Number: ")
    try:
        amount = int(input("Enter Withdrawal Amount: "))
        mycursor.execute("SELECT total_balance FROM acc WHERE acc_no = %s", (acc_no,))
        balance = mycursor.fetchone()
        if not balance or balance[0] < amount:
            print("Insufficient Balance or Invalid Account Number!")
            return
        mycursor.execute("UPDATE acc SET total_balance = total_balance - %s WHERE acc_no = %s", (amount, acc_no))
        mydatabase.commit()
        print("Amount Withdrawn Successfully!")
    except ValueError:
        print("Invalid Amount! Please enter a numeric value.")

# BALANCE ENQUIRY
def balance_enquiry():
    acc_no = input("Enter Your Account Number: ")
    mycursor.execute("SELECT total_balance FROM acc WHERE acc_no = %s", (acc_no,))
    balance = mycursor.fetchone()
    if balance:
        print(f"Your Current Balance is: {balance[0]}")
    else:
        print("Invalid Account Number!")

# CUSTOMER DETAILS
def customer_details():
    acc_no = input("Enter Your Account Number: ")
    mycursor.execute("SELECT * FROM acc WHERE acc_no = %s", (acc_no,))
    details = mycursor.fetchone()
    if details:
        print("\nCustomer Details:")
        print(f"Name: {details[0]}, Account No: {details[1]}, Address: {details[2]}, Contact: {details[3]}, Balance: {details[4]}")
    else:
        print("Invalid Account Number!")

# ACCOUNT UPDATION
def update_account():
    acc_no = input("Enter Your Account Number: ")
    new_contact = input("Enter New Contact Number: ")
    if not (new_contact.isdigit() and len(new_contact) == 10):
        print("Invalid Contact Number!")
        return
    mycursor.execute("SELECT * FROM acc WHERE acc_no = %s", (acc_no,))
    if not mycursor.fetchone():
        print("Invalid Account Number!")
        return
    mycursor.execute("UPDATE acc SET contact_no = %s WHERE acc_no = %s", (new_contact, acc_no))
    mydatabase.commit()
    print("Account Updated Successfully!")

# ACCOUNT CLOSURE
def close_account():
    acc_no = input("Enter Your Account Number: ")
    mycursor.execute("SELECT * FROM acc WHERE acc_no = %s", (acc_no,))
    if not mycursor.fetchone():
        print("Invalid Account Number!")
        return
    mycursor.execute("DELETE FROM acc WHERE acc_no = %s", (acc_no,))
    mydatabase.commit()
    print("Account Closed Successfully!")

# SHOW ALL DATA
def show_all_data():
    mycursor.execute("SELECT * FROM acc")
    records = mycursor.fetchall()
    if records:
        print("\nAll Customer Data:")
        print("{:<15} {:<10} {:<25} {:<15} {:<15}".format("Name", "Acc No", "Address", "Contact No", "Balance"))
        print("=" * 80)
        for row in records:
            print("{:<15} {:<10} {:<25} {:<15} {:<15}".format(row[0], row[1], row[2], row[3], row[4]))
    else:
        print("No Records Found!")

# MAIN PROGRAM STARTS
print("\nWELCOME TO BANK MANAGEMENT SYSTEM")
print("\t\t__________________________________________________________________________\t\t")
print("\t\t|________________________________________________________________________|\t\t")
print("\t\t|------------>>>>TOPIC OF PROJECT: BANK MANAGEMENT SYSTEM<<<<------------|\t\t")
print("\t\t|________________________________________________________________________|\t\t")
print("\t\t|------------>>>>MADE BY: ARYAN JHARIYA <<<<---------|\t\t")
print("\t\t|________________________________________________________________________|\t\t")
print("1: SIGNUP\n2: LOGIN")
choice = input("Enter Your Choice: ")
if choice == '1':
    signup()
elif choice == '2':
    login()
else:
    print("Invalid Choice! Exiting...")
