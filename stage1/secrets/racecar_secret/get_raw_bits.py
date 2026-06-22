import cv2
import numpy as np

# --- CONFIG ---
IMG_PATH = "artifacts/RaceCar.png"
OUTPUT_PREFIX = "extracted"
BIT_INDEX = 3        # which bit to extract (0 = LSB, 3 = the 4th bit, etc.)
AREA_SIZE = 128      # how many pixels of top-left square to analyze

# --- LOAD IMAGE ---
img = cv2.imread(IMG_PATH)
if img is None:
    raise FileNotFoundError("Image not found!")

# Convert BGR → RGB
img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

# Crop top-left region
h, w, _ = img.shape
print(f"Image dimensions: {w}x{h}")
region = img[:min(AREA_SIZE, h), :min(AREA_SIZE, w)]

# --- Extract bits per channel ---
channels = {"R": 0, "G": 1, "B": 2}

def extract_bits(channel_idx):
    bits = []
    for row in range(region.shape[0]):
        for col in range(region.shape[1]):
            val = region[row, col, channel_idx]
            bit = (val >> BIT_INDEX) & 1
            bits.append(bit)
    return bits

def write_bits_to_file(bits, filename):
    with open(filename, "w") as f:
        for i in range(0, len(bits), 8):  # group in bytes
            byte_bits = bits[i:i+8]
            if len(byte_bits) < 8:
                break
            f.write("".join(str(b) for b in byte_bits) + " ")
            if i % AREA_SIZE == 0:
                f.write("\n")

for name, idx in channels.items():
    bits = extract_bits(idx)
    write_bits_to_file(bits, f"{OUTPUT_PREFIX}_{name}.txt")

print("Extraction done! Files created: extracted_R.txt, extracted_G.txt, extracted_B.txt")
