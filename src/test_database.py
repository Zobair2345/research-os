
from src.database import test_connection


try:

    result = test_connection()

    print("Database connection successful!")
    print()

    print("Database:", result["database"])
    print("Username:", result["username"])
    print("Version:", result["version"])

except Exception as error:

    print("Database connection failed.")
    print(error)
