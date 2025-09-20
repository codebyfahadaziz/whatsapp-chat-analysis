import pandas as pd
import re


def txt_to_dataframe(file_path):
    """
    Convert a WhatsApp-style chat .txt file into a pandas DataFrame.
    Expects lines like: "27/03/2021, 00:00 - John: Hello!"
    """
    messages = []
    dates = []
    users = []

    # Regex to match WhatsApp datetime pattern
    pattern = r'(\d{1,2}/\d{1,2}/\d{4}, \d{1,2}:\d{2}) - (.*?): (.*)'

    with open(file_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            match = re.match(pattern, line)
            if match:
                date = match.group(1)
                user = match.group(2)
                message = match.group(3)

                dates.append(date)
                users.append(user)
                messages.append(message)

    # Create DataFrame
    df = pd.DataFrame({
        "date": pd.to_datetime(dates, format="%d/%m/%Y, %H:%M"),
        "user": users,
        "message": messages
    })

    return df
