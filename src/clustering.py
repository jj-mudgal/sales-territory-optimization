import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


def cluster_accounts(
    accounts: pd.DataFrame,
    n_clusters: int = 16,
    random_state: int = 42
) -> pd.DataFrame:
    """
    Group accounts into geographical territories using K-Means.

    Clustering is based on account latitude and longitude.
    """

    required_columns = ["account_id", "latitude", "longitude"]

    missing_columns = [
        column for column in required_columns
        if column not in accounts.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    result = accounts.copy()

    # Remove rows without geographic coordinates
    valid_coordinates = result[
        ["latitude", "longitude"]
    ].notna().all(axis=1)

    features = result.loc[
        valid_coordinates,
        ["latitude", "longitude"]
    ]

    if len(features) < n_clusters:
        raise ValueError(
            "Number of valid accounts is smaller than "
            "the number of clusters."
        )

    # Standardize geographic features
    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features)

    # K-Means clustering
    model = KMeans(
        n_clusters=n_clusters,
        random_state=random_state,
        n_init=10
    )

    labels = model.fit_predict(scaled_features)

    # Store cluster labels
    result["cluster"] = pd.NA
    result.loc[valid_coordinates, "cluster"] = labels

    # Make territory IDs start from 1
    result["territory_id"] = result["cluster"].apply(
        lambda x: int(x) + 1 if pd.notna(x) else pd.NA
    )

    return result