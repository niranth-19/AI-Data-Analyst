import uuid

datasets = {}


def save_dataset(df):
    dataset_id = str(uuid.uuid4())

    datasets[dataset_id] = df

    return dataset_id


def get_dataset(dataset_id):
    return datasets.get(dataset_id)


def delete_dataset(dataset_id):
    if dataset_id in datasets:
        del datasets[dataset_id]


def update_dataset(dataset_id, df):

    if dataset_id in datasets:
        datasets[dataset_id] = df
        return True

    return False