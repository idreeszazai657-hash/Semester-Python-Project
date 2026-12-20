
from pathlib import Path

import pandas as pd


# Find the main project folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Dataset locations
FAKE_FILE = PROJECT_ROOT / "data" / "raw" / "Fake.csv"
TRUE_FILE = PROJECT_ROOT / "data" / "raw" / "True.csv"

# Where the cleaned dataset will be saved
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "news_dataset.csv"


def load_dataset(file_path, label):
    """Load one CSV file and assign its news label."""

    if not file_path.exists():
        raise FileNotFoundError(f"Dataset file not found: {file_path}")

    data = pd.read_csv(file_path)

    required_columns = ["title", "text"]

    for column in required_columns:
        if column not in data.columns:
            raise ValueError(
                f"Required column '{column}' is missing from {file_path.name}"
            )

    # Replace missing titles and article text with empty values
    data["title"] = data["title"].fillna("")
    data["text"] = data["text"].fillna("")

    # Combine title and article text
    data["content"] = (
        data["title"].astype(str) + " " + data["text"].astype(str)
    ).str.strip()

    # Keep only the content and label
    data = data[["content"]].copy()
    data["label"] = label

    return data


def prepare_dataset():
    """Combine, clean and save fake and real news articles."""

    print("Loading fake news dataset...")
    fake_data = load_dataset(FAKE_FILE, 0)

    print("Loading real news dataset...")
    real_data = load_dataset(TRUE_FILE, 1)

    print("Combining datasets...")
    combined_data = pd.concat(
        [fake_data, real_data],
        ignore_index=True
    )

    # Remove empty articles
    combined_data = combined_data[
        combined_data["content"].str.strip() != ""
    ]

    # Remove duplicate articles
    combined_data = combined_data.drop_duplicates(
        subset=["content"]
    )

    # Shuffle the records
    combined_data = combined_data.sample(
        frac=1,
        random_state=42
    ).reset_index(drop=True)

    # Create the output folder if it does not exist
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save cleaned dataset
    combined_data.to_csv(
        OUTPUT_FILE,
        index=False
    )

    fake_count = (combined_data["label"] == 0).sum()
    real_count = (combined_data["label"] == 1).sum()

    print("\nData preprocessing completed!")
    print(f"Fake articles: {fake_count}")
    print(f"Real articles: {real_count}")
    print(f"Total articles: {len(combined_data)}")
    print(f"Saved dataset to: {OUTPUT_FILE}")


if __name__ == "__main__":
    try:
        prepare_dataset()
    except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
        print(f"Data preprocessing error: {error}")
