import hashlib


seed = 'TheByteOf78'

print(f"For 0: {seed}\n")

try:
    with open('seed_chain.txt', 'w') as f:
        for i in range(76):
            seed = hashlib.sha256(seed.encode('utf-8')).hexdigest()
            print(f"For {i+1}: {seed}\n")
            f.write(seed + "\n")
finally:
    print("Terminou!")
