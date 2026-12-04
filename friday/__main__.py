import os
import time


def main():
    db_path = os.environ.get("FRIDAY_DB", "friday.db")
    print(f"FRIDAY is starting in her box.")
    print(f"Database location: {db_path}")
    print(
        f"API Key configured: {'Yes' if os.environ.get('FRIDAY_API_KEY') else 'No'}")
    # In a real app, you'd start your web server or bot loop here.
    while True:
        time.sleep(60)


if __name__ == "__main__":
    main()
