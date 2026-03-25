import json

with open("run1.json") as f:
    data = json.load(f)

names = [ex["canonical_name"] for ex in data]
print(f"Total: {len(data)} exercises\n")
print("\n".join(names))