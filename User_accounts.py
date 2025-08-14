import mysql.connector

#enables connection to MySQL for username database
db = mysql.connector.connect(user="root", password="password",
                            host="localhost",
                            database="teambuilder")

#cursor object to interact with the username database
cursor = db.cursor()

'''
Creates a new table (if one doesn't already exist) in the MySQL databse. The table is called 'user_accounts'.
This table has two columns, 'username' and 'password'.
They store strings up to 255 characters.
'''
#creates table for username database
cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_accounts (
        id INTEGER PRIMARY KEY AUTO_INCREMENT,
        username VARCHAR(255) NOT NULL,
        password VARCHAR(255) NOT NULL
    )
""")
#creates user accounts for testing
username1, password1 = "mike123", "mikepassword"
username2, password2 = "samantha", "sampassword"
cursor.execute("INSERT INTO user_accounts (username, password) VALUES (%s, %s)", (username1, password1))
cursor.execute("INSERT INTO user_accounts (username, password) VALUES (%s, %s)", (username2, password2))
#commits the database
db.commit()