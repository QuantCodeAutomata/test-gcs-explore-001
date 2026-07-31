"""List top-level prefixes (folders) and files in a GCS bucket."""

from google.cloud import storage

BUCKET_NAME = "lcm-data-lime-fintech"


def list_top_level(bucket_name: str) -> None:
    client = storage.Client()
    iterator = client.list_blobs(bucket_name, delimiter="/")

    # Consuming the iterator populates iterator.prefixes
    top_level_blobs = list(iterator)

    prefixes = sorted(iterator.prefixes or [])
    files = sorted(blob.name for blob in top_level_blobs)

    print(f"Bucket: gs://{bucket_name}")
    print()

    if prefixes:
        print("Top-level prefixes (folders):")
        for prefix in prefixes:
            print(f"  gs://{bucket_name}/{prefix}")
    else:
        print("Top-level prefixes (folders): (none)")

    print()

    if files:
        print("Top-level files:")
        for name in files:
            print(f"  gs://{bucket_name}/{name}")
    else:
        print("Top-level files: (none)")

    print()
    print("GCS_TEST_OK")


if __name__ == "__main__":
    list_top_level(BUCKET_NAME)
