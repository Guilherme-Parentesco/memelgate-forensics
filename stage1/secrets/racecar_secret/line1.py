import cv2
import numpy as np

# --- CONFIG ---
IMG_PATH = "triangle_crop.png"
BITS_PER_BYTE = 8

# --- LOAD IMAGE ---
img = cv2.imread(IMG_PATH)
if img is None:
    raise FileNotFoundError("Image not found!")

# Convert from BGR to RGB
img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

# --- EXTRACT DIAGONAL LSBs ---
h, w, _ = img.shape
limit = min(h, w)  # so we stay inside bounds


# --- Extract 4 LSBs from each channel, then concatenate according to order ---
orders = ['RGB', 'RBG', 'BGR', 'BRG', 'GRB', 'GBR']
bits_4lsb_dict = {order: [] for order in orders}
for i in range(limit):
    r, g, b = img[0, i]
    # Extract 4 LSBs from each channel
    bits_r = [(r >> k) & 1 for k in range(4)]
    bits_g = [(g >> k) & 1 for k in range(4)]
    bits_b = [(b >> k) & 1 for k in range(4)]
    channel_bits = {'R': bits_r, 'G': bits_g, 'B': bits_b}
    for order in orders:
        for ch in order:
            bits_4lsb_dict[order].extend(channel_bits[ch])

# convert to numpy arrays
for order in orders:
    bits_4lsb_dict[order] = np.array(bits_4lsb_dict[order], dtype=np.uint8)

# write bits to files
def write_bits_to_file(bits, fname):
    pad_len = (-len(bits)) % 8
    if pad_len:
        bits = np.pad(bits, (0, pad_len), 'constant')
    byte_vals = [
        sum([bits[i+j] << (7-j) for j in range(8)])
        for i in range(0, len(bits), 8)
    ]
    with open(fname, "wb") as f:
        f.write(bytearray(byte_vals))

# Save all 4 LSBs for all orders
for order in orders:
    write_bits_to_file(bits_4lsb_dict[order], f"racecar/extracted_bits_line1_4lsb_{order}.bin")

print("Extracted bits saved for all RGB orders (4LSB and 4th LSB)")