import uuid
from datetime import datetime

analysis_history = []


def save_history(dataset_name, action, details):

    history = {
        "history_id": str(uuid.uuid4()),
        "dataset_name": dataset_name,
        "action": action,
        "details": details,
        "timestamp": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    }

    analysis_history.append(history)

    return history


def get_history():

    return analysis_history