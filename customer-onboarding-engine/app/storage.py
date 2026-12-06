
import json
from pathlib import Path
from tempfile import NamedTemporaryFile


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "customer_records.json"
)


def load_customers(path: Path = DATA_FILE) -> dict:
    if not path.exists():
        return {}

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_customers(
    customers: dict,
    path: Path = DATA_FILE
) -> None:

    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = None

    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f"{path.stem}_",
            suffix=".tmp",
            delete=False
        ) as file:

            temporary_path = Path(file.name)

            json.dump(
                customers,
                file,
                indent=4,
                allow_nan=False
            )

        temporary_path.replace(path)

    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
