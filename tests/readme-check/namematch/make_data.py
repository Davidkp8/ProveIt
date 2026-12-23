"""Write data/pairs.csv: pairs of company names, labelled as same company or not."""
import csv
import random

A = ["Northwind", "Bluefin", "Sable", "Orchard", "Café Lumière", "Peña", "Granite", "Müller", "Harbor", "Juniper", "Åkerman", "Tessel"]
B = ["Logistics", "Foods", "Systems", "Travel", "Textiles", "Energy", "Dental", "Media", "Marine", "Optics"]
C = ["Ltd", "GmbH", "SL", "Inc", "AB", ""]
PLAIN = str.maketrans("éèñüÅ", "eenuA")


def noisy(name, rng):
    if rng.random() < 0.6:
        name = name.translate(PLAIN)
    if rng.random() < 0.5:
        name = name.upper()
    for _ in range(rng.choice([0, 1, 2, 4, 6])):
        i = rng.randrange(len(name))
        name = name[:i] + name[i + 1:]
    return name


def main(n=10_000, seed=7):
    rng = random.Random(seed)
    with open("data/pairs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["split", "left", "right", "same"])
        for i in range(n):
            a, b, c = rng.choice(A), rng.choice(B), rng.choice(C)
            same = rng.random() < 0.4
            if same:
                other = noisy(f"{a} {b} {rng.choice(C)}".strip(), rng)
            else:
                x, y = (rng.choice(A), b) if rng.random() < 0.5 else (a, rng.choice(B))
                if (x, y) == (a, b):
                    x = rng.choice([k for k in A if k != a])
                other = noisy(f"{x} {y} {c}".strip(), rng)
            w.writerow(["valid" if i < n // 2 else "test", f"{a} {b} {c}".strip(), other, int(same)])
    print(f"{n} pairs written")


if __name__ == "__main__":
    main()
