import random
import string
import time
import json
import os

FILE_NAME = "users.json"
users = {}
current_user = None

# Load users when app starts
if os.path.exists(FILE_NAME):
    with open(FILE_NAME, "r") as f:
        users = json.load(f)

def save_users():
    with open(FILE_NAME, "w") as f:
        json.dump(users, f, indent=4)

def popup(title, message):
    print("\n" + "="*40)
    print(f"  {title}")
    print("="*40)
    print(f"  {message}")
    print("="*40 + "\n")
    time.sleep(1.5)

def generate_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

def sign_up():
    popup("WELCOME", "Welcome to BATTERY TRANSFER APP! 🔋")
    print("\n--- SIGN UP ---")
    username = input("Username: ")
    phone_email = input("Phone/Email: ")
    
    if phone_email in users:
        popup("ERROR", "This phone/email already registered!")
        return
    
    while True:
        password = input("Password (min 6 chars): ")
        if len(password) >= 6:
            break
        print("Password too short!")
    
    while True:
        lock_code = input("4-digit app lock code: ")
        if len(lock_code) == 4 and lock_code.isdigit():
            break
        print("Must be 4 digits!")
    
    user_code = generate_code()
    
    users[phone_email] = {
        "username": username,
        "password": password,
        "lock_code": lock_code,
        "user_code": user_code,
        "battery": 100,
        "history": []
    }
    save_users() # SAVE HERE
    popup("CONGRATULATIONS!", 
          f"Sign up successful! \nYou can now:\n1. Send % to friends\n2. Request %\n3. View History\nYour Code: {user_code}\nSave this code!")

def login():
    global current_user
    popup("WELCOME BACK", "Please login to continue")
    print("\n--- LOGIN ---")
    login_id = input("Username/Phone/Email: ")
    password = input("Password: ")
    
    for key, val in users.items():
        if (key == login_id or val["username"] == login_id) and val["password"] == password:
            current_user = key
            popup("LOGIN SUCCESS", 
                  f"Welcome back {val['username']}! \nYour Battery: {val['battery']}%\nYour Code: {val['user_code']}")
            return True
    popup("ERROR", "Login failed. Check password")
    return False

# ... keep the rest of send_request, show_history, find_user_by_code same ...
# BUT add save_users() after battery changes

def send_request():
    global users
    user = users[current_user]
    popup("NEW REQUEST", "Let's send a request 🔋")
    opp_code = input("Put opponent code: ")
    opp_key, opp_user = find_user_by_code(opp_code)
    
    if not opp_user:
        popup("ERROR", "Code not found!")
        return
    
    try:
        amount = int(input("Put amount of %: "))
    except:
        popup("ERROR", "Invalid amount")
        return
    
    popup("REQUEST SENT", f"Sending request of {amount}% to {opp_user['username']}...")
    popup("INCOMING REQUEST", f"PA is requesting {amount}% from you")
    
    if opp_user["battery"] >= amount:
        choice = input("Do you want to send? (yes/no): ").lower()
        if choice == "yes":
            sent_amount = amount
        else:
            sent_amount = int(input("Choose amount lower than your %: "))
    else:
        popup("LOW BATTERY", f"You only have {opp_user['battery']}%")
        sent_amount = int(input("Choose amount you have: "))
    
    if sent_amount < amount:
        popup("OFFER RECEIVED", 
              f">>the user Does not have the amount you requested thanks\nclick to receive {sent_amount}% \nor \nclick x to reject %<<<")
        accept = input("Your choice: ").lower()
        if "receive" in accept or str(sent_amount) in accept:
            final_amount = sent_amount
            popup("ACCEPTED", f"You accepted {sent_amount}%")
        else:
            popup("REJECTED", "You rejected the offer")
            final_amount = 0
    else:
        final_amount = sent_amount
        popup("SUCCESS", f"Full {final_amount}% sent!")
    
    if final_amount > 0:
        opp_user["battery"] -= final_amount
        user["battery"] += final_amount
        transaction = f"Received {final_amount}% from {opp_user['username']}"
        opp_transaction = f"Sent {final_amount}% to {user['username']}"
        user["history"].append(transaction)
        opp_user["history"].append(opp_transaction)
        save_users() # SAVE HERE TOO

def find_user_by_code(code):
    for key, val in users.items():
        if val["user_code"] == code:
            return key, val
    return None, None

def show_history():
    user = users[current_user]
    popup("HISTORY", "Your transaction history")
    if not user["history"]:
        print("No transactions yet")
    for i, h in enumerate(user["history"], 1):
        print(f"{i}. {h}")

popup("WELCOME TO BATTERY TRANSFER APP", "The app where you can trade battery % with friends 🔋")

while True:
    print("\n==== MAIN MENU ====")
    print("1. Sign Up")
    print("2. Login")
    print("3. Exit")
    choice = input("Choose: ")
    
    if choice == "1":
        sign_up()
    elif choice == "2":
        if login():
            while True:
                print("\n1. Request %")
                print("2. View History")
                print("3. Logout")
                sub = input("Choose: ")
                if sub == "1":
                    send_request()
                elif sub == "2":
                    show_history()
                elif sub == "3":
                    popup("LOGOUT", "See you next time!")
                    break
    elif choice == "3":
        popup("GOODBYE", "Thanks for using Battery Transfer App!")
        break
