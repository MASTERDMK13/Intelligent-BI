import warnings
# This hides the Python 3.14 compatibility warning
warnings.filterwarnings("ignore", message="Core Pydantic V1 functionality")

from langchain_community.utilities.sql_database import SQLDatabase

# 1. DATABASE CREDENTIALS
# If your password is '123', make sure it stays in the password variable ONLY.
user = "Your_User"
pword = "Your_Password" 
host = "localhost"
db_name = "classicmodels"

# 2. THE CORRECT CONNECTION STRING
# It must resolve to: mysql+pymysql://root:123@localhost/classicmodels
uri = f"mysql+pymysql://{user}:{pword}@{host}/{db_name}"

try:
    # We use the cleaned URI here
    db = SQLDatabase.from_uri(uri)
    print("--- CONNECTION SUCCESSFUL ---")
    print("AI found these tables:", db.get_usable_table_names())
except Exception as e:
    print("--- CONNECTION FAILED ---")
    # This will print the error so we can see if it's a password issue (1045)
    print(f"Error Details: {e}")