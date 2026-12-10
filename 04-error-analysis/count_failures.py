import csv
from collections import Counter

INPUT_FILE = "04-error-analysis/traces.csv"   # the file after you filled in 'note' and 'category' in Excel

# Excel in Latvia/Europe often saves CSV with ";" instead of ","; this detects it automatically
with open(INPUT_FILE, encoding="utf-8-sig") as file:
    sample = file.read(5000)
    file.seek(0)
    delimiter = ";" if sample.count(";") > sample.count(",") else ","
    rows = list(csv.DictReader(file, delimiter=delimiter))

categories = [row["category"].strip() for row in rows if row.get("category", "").strip()]
counts = Counter(categories)
total_traces = len(rows)
total_failures = len(categories)

print(f"Traces: {total_traces}")
print(f"Traces with a failure: {total_failures} ({total_failures / total_traces:.0%})")
print(f"Traces without a failure: {total_traces - total_failures}\n")

print("FAILURE TAXONOMY (biggest first)")
print("-" * 50)
for category, count in counts.most_common():
    print(f"{count:3d}  ({count / total_failures:.0%} of failures)  {category}")

print("\nTop 2 to automate:")
for category, count in counts.most_common(2):
    print(f"  - {category} ({count} traces)")