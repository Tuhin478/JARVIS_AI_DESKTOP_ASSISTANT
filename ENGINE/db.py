import sqlite3
from config import ASSISTANT_NAME

# Connect to the assistant database
# -------------------------------------------------
con = sqlite3.connect(f"{ASSISTANT_NAME}.db")
cursor = con.cursor()
# -------------------------------------------------


# -----------------------------------------------------------MAIN_START[1]---------------------------------------------------------------


# ------------------------------------------------
# CREATE TABLES...............................[1]
# ------------------------------------------------


# ------------------------------------------------
# CREATE A TABLE FOR SYSTEM COMMANDS START.....[2]
# ------------------------------------------------

# System commands table
cursor.execute("""
CREATE TABLE IF NOT EXISTS sys_command (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100),
    path VARCHAR(1000)
)
""")


# ------------------------------------------------
# CREATE A TABLE FOR SYSTEM COMMANDS END.......[2]
# ------------------------------------------------

# -----------------------------------------------------
# CREATE A TABLE FOR SYSTEM WEB COMMANDS START......[3]
# -----------------------------------------------------

# Web commands table
cursor.execute("""
CREATE TABLE IF NOT EXISTS web_command (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100),
    url VARCHAR(1000)
)
""")

# ------------------------------------------------
# CREATE A TABLE FOR SYSTEM WEB COMMANDS END...[3]
# ------------------------------------------------

# ------------------------------------------------
# CREATE A TABLE FOR SYSTEM CONTACTS START......[4]
# ------------------------------------------------

# Contacts table
cursor.execute("""
CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY,
    name VARCHAR(200),
    mobile_no VARCHAR(255),
    email VARCHAR(255) NULL
)
""")


# ------------------------------------------------
# CREATE A TABLE FOR SYSTEM CONTACTS END.......[4]
# ------------------------------------------------


# ------------------------------------------------
# CREATE TABLES END........................... [1]
# ------------------------------------------------


# -----------------------------------------------------------MAIN_END[1]---------------------------------------------------------------

# -----------------------------------------------------------MAIN_START[2]---------------------------------------------------------------

# ------------------------------------------------
# FOR INSERTING DATA INTO TABLES START.........[5]
# ------------------------------------------------

# .................................................................
# ADD A NEW SYSTEM COMMAND TO THE SYS_COMMAND TABLE START.......[6]
# .................................................................


# ID (1-500), APP NAME, APPLICATION PATH

cursor.execute("""
INSERT OR IGNORE INTO sys_command (id, name, path)
VALUES (?, ?, ?)
""", (
    1,
    "word",
    r"C:\\ProgramData\\Microsoft\\Windows\\Start Menu\\Programs\\Word.lnk"
))


# .............................................................
# ADD A NEW SYSTEM COMMAND TO THE SYS_COMMAND TABLE END.....[6]
# .............................................................




# ..........................................................
# ADD A NEW WEB COMMAND TO THE WEB_COMMAND TABLE START...[7]
# ..........................................................


# ID (501-1000), WEBAPP NAME, URL
# ...............................

cursor.execute("""
INSERT OR IGNORE INTO web_command (id, name, url)
VALUES (?, ?, ?)
""", (
    501,                                     #ID (501-1000)
    "youtube",                               #WEBAPP NAME
    "https://www.youtube.com/"               #URL
))


# .......................................................
# ADD A NEW WEB COMMAND TO THE WEB_COMMAND TABLE END..[7]
# .......................................................



# ....................................................
# ADD A NEW CONTACT TO THE CONTACTS TABLE START....[8]
# ....................................................


# ADD YOUR PERSONAL CONTACTS LOCALLY.
# DO NOT UPLOAD PERSONAL CONTACT INFORMATION TO GITHUB.
# .....................................................


cursor.execute(
    "INSERT INTO contacts (name, mobile_no, email) VALUES (?, ?, ?)",
    ("Example", 
     "0000000000", 
     "example@email.com"
     )
)



con.commit()    # SAVE CHANGES TO THE DATABASE


# ....................................................
# ADD A NEW CONTACT TO THE CONTACTS TABLE END......[8]
# ....................................................




# ------------------------------------------------
# FOR INSERTING DATA INTO TABLES END...........[5]
# ------------------------------------------------


# -----------------------------------------------------------MAIN_END[2]---------------------------------------------------------------

# -----------------------------------------------------------MAIN_START[3]---------------------------------------------------------------


# -------------------------------------------------------------
# TESTING MODULE START......................................[9]
# -------------------------------------------------------------



# SEARCH SYSTEM COMMAND
# .....................

app_name = "word"
cursor.execute(
    "SELECT path FROM sys_command WHERE name = ?",
    (app_name,)
)
results = cursor.fetchall()

if results:
    print(results[0][0])
else:
    print("No matching record found.")





# -------------------------------------------------------------
# IMPORT CONTACTS FROM CSV START............................[10]
# -------------------------------------------------------------



# PERSONAL CONTACT CSV FILES SHOULD REMAIN PRIVATE.
# .................................................


import csv

desired_columns_indices = [0, 30]

with open("contacts.csv", "r", encoding="utf-8") as csvfile:
    csvreader = csv.reader(csvfile)

    for row in csvreader:
        selected_data = [row[i] for i in desired_columns_indices]

        cursor.execute(
            """
            INSERT INTO contacts (name, mobile_no)
            VALUES (?, ?)
            """,
            tuple(selected_data)
        )


con.commit() # SAVE CHANGES TO THE DATABASE AFTER IMPORTING CONTACTS FROM CSV


# -------------------------------------------------------------
# IMPORT CONTACTS FROM CSV END.............................[10]
# -------------------------------------------------------------


# -------------------------------------------------------------
# SEARCH CONTACT START......................................[11]
# -------------------------------------------------------------


query = "TUHIN"
query = query.strip().lower()

cursor.execute(
    """
    SELECT mobile_no FROM contacts
    WHERE LOWER(name) LIKE ?
    """,
    ('%' + query + '%',)
)

results = cursor.fetchall()

if results:
    print(results[0][0])
else:
    print("No matching contact found.")



con.close()   # Close database connection



# -------------------------------------------------------------
# SEARCH CONTACT END.......................................[11]
# -------------------------------------------------------------




# -------------------------------------------------------------
# TESTING MODULE END........................................[9]
# -------------------------------------------------------------


# -----------------------------------------------------------MAIN_END[3]---------------------------------------------------------------