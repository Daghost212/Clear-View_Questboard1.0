import json

# Path to your quests file
FILE_PATH = "quests.json"


def clean_quests_json():
    try:
        # Read the file
        with open(FILE_PATH, "r") as f:
            raw = f.read()

        # Try loading JSON safely
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            print("Invalid JSON detected, attempting line-by-line fix...")
            # Remove extra closing braces at the end
            raw = raw.rstrip(" \n\t}")
            raw += "}"
            data = json.loads(raw)

        # Ensure top-level fields exist
        if "quests" not in data:
            data["quests"] = []
        if "xp" not in data:
            data["xp"] = 0
        if "level" not in data:
            data["level"] = 1
        if "title" not in data:
            data["title"] = "Initiate"

        # Save cleaned JSON
        with open(FILE_PATH, "w") as f:
            json.dump(data, f, indent=2)

        print(f"✅ {FILE_PATH} cleaned successfully!")

    except Exception as e:
        print(f"❌ Error cleaning JSON: {e}")


if __name__ == "__main__":
    clean_quests_json()
