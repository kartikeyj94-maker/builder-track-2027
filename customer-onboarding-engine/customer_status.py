"""Read customer statuses from a text file and report completion stats."""

import sys

FILE_NAME = sys.argv[1] if len(sys.argv) > 1 else "customers.txt"


def main():
    total = 0
    completed = 0

    # 1. Open and read the file
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue  # skip blank lines

                parts = line.split(",")
                if len(parts) != 2:
                    print(f"Skipping malformed line: {line}")
                    continue

                name, status = parts[0].strip(), parts[1].strip()
                total += 1

                # 2. Count customers with Completed status
                if status.lower() == "completed":
                    completed += 1
    except FileNotFoundError:
        print(f"Error: '{FILE_NAME}' not found.")
        return

    # 3. Calculate the completion percentage
    percentage = (completed / total * 100) if total > 0 else 0

    # 4. Print the results
    print(f"Total customers: {total}")
    print(f"Completed customers: {completed}")
    print(f"Completion percentage: {percentage:.2f}%")


if __name__ == "__main__":
    main()