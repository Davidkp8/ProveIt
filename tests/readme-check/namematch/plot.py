"""Print the comparison shown in the README as a text chart."""
MEMORY_MB = {"namematch": 38, "fuzzy library": 210}

for name, value in MEMORY_MB.items():
    print(f"{name:<14}{'#' * (value // 5)} {value} MB")
