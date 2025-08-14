import tkinter as tk
from tkinter import messagebox
from logzero import logger, logfile
from User_accounts import cursor, db
#creates logfile
logfile("events.log")

#function for registration button click
def register_button_click():
    logger.info("Getting registration data")

    #gets the entered username and password
    new_username = new_username_entry.get()
    new_password = new_password_entry.get()

    #validation
    cursor.execute("SELECT * FROM user_accounts WHERE username = %s", (new_username,))
    if cursor.fetchone() is not None:
        messagebox.showerror("Registration Failed", "Username already exists.")
    elif len(new_username) < 5:
        messagebox.showerror("Registration Failed", "Username must be at least 5 characters long.")
    elif len(new_password) < 5:
        messagebox.showerror("Registration Failed", "Password must be at least 5 characters long.")
    else:
        #adds the new username and password to the user_accounts database
        try:
            cursor.execute("INSERT INTO user_accounts (username, password) VALUES (%s, %s)", (new_username, new_password))
            db.commit()
            messagebox.showinfo("Registration Successful", f"Welcome, {new_username}!")
        except:
            logger.error("Error while registering user.")

#procedure to run teambuilder application        
def open_teambuilder():
    root.quit()
    logger.info("Opening Teambuilder")
    try:    
        import Teambuilder
        #runs the teambuilder application using the logged in user
        Teambuilder.start_teambuilder(logged_in_user)
    except ImportError: #catches an exception and logs the error
        logger.error("Error while opening teambuilder.")


#function for login button click
def login_button_click():
    global logged_in_user
    global username
    #gets the entered username and password
    username = username_entry.get()
    password = password_entry.get()
    
    #checks if the entered username exists in the user_accounts database
    cursor.execute("SELECT password FROM user_accounts WHERE username = %s", (username,))
    #fetches result after executing the query
    result = cursor.fetchone()
    
    if result is not None:
        #if the username exists, checks the password
        if result[0] == password:
            logged_in_user = username
            #if the password is correct
            messagebox.showinfo("Login Successful", f"Welcome, {username}!")
            #run procedure to import the teambuilder.py module with logged in user
            open_teambuilder()

        else:
            #if the password is incorrect
            messagebox.showerror("Login Failed", "Incorrect password.")
            #reset cursor to prevent unread result remaining
            cursor.reset()

    else:
        #if the username doesn't exist
        messagebox.showerror("Login Failed", "Username not found.")
        #reset cursor to prevent unread result remaining
        cursor.reset()


#creates the main application window
root = tk.Tk()
root.title("Pokemon Team Builder")

#adds a title label
title_label = tk.Label(root, text="Welcome to Pokemon Team Builder", font=("Calibri", 14))
title_label.pack(pady=20, padx=20)

#creates a frame for the login widgets
login_frame = tk.Frame(root)
login_frame.pack()

#adds a label for the username
username_label = tk.Label(login_frame, text="Username:")
username_label.grid(row=0, column=0, padx=10, pady=5, sticky="e")

#adds an entry field for the username
username_entry = tk.Entry(login_frame)
username_entry.grid(row=0, column=1, padx=10, pady=5)

#adds a label for the password
password_label = tk.Label(login_frame, text="Password:")
password_label.grid(row=1, column=0, padx=10, pady=5, sticky="e")

#adds an entry field for the password (use 'show' option to mask the password)
password_entry = tk.Entry(login_frame, show="*")
password_entry.grid(row=1, column=1, padx=10, pady=5)

#adds a login button
login_button = tk.Button(login_frame, text="Login", command=login_button_click)
login_button.grid(row=2, columnspan=2, pady=10)

#creates a frame for the registration widgets
registration_frame = tk.Frame(root)
registration_frame.pack()

#adds a registration button
register_button = tk.Button(registration_frame, text="Register", command=register_button_click)
register_button.grid(row=2, columnspan=2, pady=10)

#adds a label for the new username
new_username_label = tk.Label(registration_frame, text="New Username:")
new_username_label.grid(row=0, column=0, padx=10, pady=5, sticky="e")

#adds an entry field for the new username
new_username_entry = tk.Entry(registration_frame)
new_username_entry.grid(row=0, column=1, padx=10, pady=5)

#adds a label for the new password
new_password_label = tk.Label(registration_frame, text="New Password:")
new_password_label.grid(row=1, column=0, padx=10, pady=5, sticky="e")

#adds an entry field for the new password (use 'show' option to mask the password)
new_password_entry = tk.Entry(registration_frame, show="*")
new_password_entry.grid(row=1, column=1, padx=10, pady=5)


#starts the main application loop
root.mainloop()
