import random

from logcompact import compact, expand


def sample(n=50_000, seed=11):
    rng = random.Random(seed)
    ips = [f"10.{rng.randrange(256)}.{rng.randrange(256)}.{rng.randrange(256)}" for _ in range(900)]
    paths = [f"/shop/{rng.choice(['shoes', 'hats', 'coats'])}/item-{i:04d}" for i in range(400)]
    agents = [f"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/{v}.0.0.0 Safari/537.36" for v in range(100, 125)]
    return ["\t".join([rng.choice(ips), rng.choice(paths), rng.choice(agents), rng.choice(["200", "200", "200", "304", "404"]), str(rng.randrange(200, 90_000))]) for _ in range(n)]


lines = sample()
packed = compact(lines)
before = len("\n".join(lines).encode())
after = len(packed.encode())
print(f"lines: {len(lines)}")
print(f"before: {before} bytes")
print(f"after: {after} bytes")
print(f"ratio: {before / after:.3f}")
print(f"round trip ok: {expand(packed) == lines}")
