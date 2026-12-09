import hashlib
import pandas as pd

def generate_hash_chain(df):
    previous_hash = "0"
    secured_logs = []

    for _, row in df.iterrows():

        log_string = "|".join(
            str(value) for value in row.values
        )

        combined = log_string + previous_hash

        current_hash = hashlib.sha256(
            combined.encode()
        ).hexdigest()

        secured_log = row.to_dict()

        secured_log["previous_hash"] = previous_hash
        secured_log["current_hash"] = current_hash

        secured_logs.append(secured_log)

        previous_hash = current_hash

    return secured_logs
