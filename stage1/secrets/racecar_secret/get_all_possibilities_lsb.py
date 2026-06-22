#!/usr/bin/env python3
"""
Python script for systematic LSB-4 extraction from triangular crop image.
This code tries permutations of channel orders, bit-order (msb->lsb or lsb->msb within the 4 LSBs), 
and traversal orders (horizontal, vertical, diagonal1, diagonal2).
It extracts a bitstream and turns into bytes, then generates xxd outputs for exploration.
The triangular region is assumed: for row in range(h): for col in range(w-row).
"""

from PIL import Image
import itertools
import os
import subprocess
import sys
import argparse


def get_channel_permutations():
    """Generate all non-empty ordered combinations (length 1..3) of R,G,B with RGB first"""
    return [('R','G','B'), ('R','B','G'), ('G','R','B'), ('G','B','R'), ('B','R','G'), ('B','G','R')]


def create_traversal_functions(w, h):
    """Create traversal functions for the triangular region"""
    
    def tri_horizontal_left_to_right():
        for r in range(h):
            for c in range(w - r):
                yield r, c

    def tri_horizontal_right_to_left():
        for r in range(h):
            for c in range(w - r - 1, -1, -1):
                yield r, c

    def tri_vertical_top_down():
        # iterate columns first, top to down; note triangular region depends on row, so skip invalid coords
        for c in range(w):
            for r in range(h):
                if c < (w - r):
                    yield r, c

    def tri_vertical_bottom_up():
        for c in range(w-1, -1, -1):
            for r in range(h-1, -1, -1):
                if c < (w - r):
                    yield r, c

    def tri_diagonal_1_left_to_right():
        # diagonal by increasing (r+c) sum (NW->SE diagonals), left-to-right within each diagonal
        # but must respect triangular mask c < w-r
        maxs = (h-1) + (w-1)
        for s in range(maxs+1):
            coords = []
            for r in range(h):
                c = s - r
                if 0 <= c < w and c < (w - r):
                    coords.append((r,c))
            # left-to-right means increasing c (which corresponds to decreasing r here), sort by c then r
            coords.sort(key=lambda x: (x[1], x[0]))
            for rc in coords:
                yield rc

    def tri_diagonal_1_right_to_left():
        # same diag but reversed order within diag
        maxs = (h-1) + (w-1)
        for s in range(maxs+1):
            coords = []
            for r in range(h):
                c = s - r
                if 0 <= c < w and c < (w - r):
                    coords.append((r,c))
            coords.sort(key=lambda x: (x[1], x[0]), reverse=True)
            for rc in coords:
                yield rc

    def tri_diagonal_2_left_to_right():
        # other diagonal direction: iterate by difference (c - r) or r - c diagonals; we'll use (r - c) constant
        mind = -(w-1)
        maxd = h-1
        for d in range(mind, maxd+1):
            coords = []
            for r in range(h):
                c = r - d
                if 0 <= c < w and c < (w - r):
                    coords.append((r,c))
            coords.sort(key=lambda x: (x[1], x[0]))
            for rc in coords:
                yield rc

    def tri_diagonal_2_right_to_left():
        mind = -(w-1)
        maxd = h-1
        for d in range(mind, maxd+1):
            coords = []
            for r in range(h):
                c = r - d
                if 0 <= c < w and c < (w - r):
                    coords.append((r,c))
            coords.sort(key=lambda x: (x[1], x[0]), reverse=True)
            for rc in coords:
                yield rc

    return {
        'h_lr': tri_horizontal_left_to_right,
        'h_rl': tri_horizontal_right_to_left,
        'v_td': tri_vertical_top_down,
        'v_bu': tri_vertical_bottom_up,
        'd1_lr': tri_diagonal_1_left_to_right,
        'd1_rl': tri_diagonal_1_right_to_left,
        'd2_lr': tri_diagonal_2_left_to_right,
        'd2_rl': tri_diagonal_2_right_to_left
    }


def extract_bits_for_pixel(pixel, channel_order, bit_order):
    """Extract bits from a pixel according to channel order and bit order"""
    # pixel is (R,G,B) tuple values 0-255
    chmap = {'R': 0, 'G': 1, 'B': 2}
    bits = []
    for ch in channel_order:
        val = pixel[chmap[ch]]
        # take 4 LSBs
        lsb4 = val & 0x0F  # lower 4 bits
        # convert to 4-bit list msb->lsb e.g. bit3 bit2 bit1 bit0
        b3 = (lsb4 >> 3) & 1
        b2 = (lsb4 >> 2) & 1
        b1 = (lsb4 >> 1) & 1
        b0 = (lsb4 >> 0) & 1
        if bit_order == 'msb_to_lsb':
            bits.extend([b3, b2, b1, b0])
        else:
            bits.extend([b0, b1, b2, b3])
    return bits


def bits_to_bytes(bits):
    """Convert bit list to bytes"""
    # pad bits to multiple of 8 with zeros at end
    n = len(bits)
    pad = (8 - (n % 8)) % 8
    bits = bits + [0] * pad
    b = bytearray()
    for i in range(0, len(bits), 8):
        val = 0
        for j in range(8):
            val = (val << 1) | bits[i + j]
        b.append(val)
    return bytes(b)


def printable_ratio(bs):
    """Compute printable ASCII ratio (keeping for potential future use)"""
    if len(bs) == 0:
        return 0.0
    printable = sum(1 for c in bs if 32 <= c < 127 or c in (9, 10, 13))
    return printable / len(bs)


def process_image(img_path, output_dir):
    """Main processing function"""
    # Load image
    if not os.path.exists(img_path):
        print(f"Error: Image file '{img_path}' not found!")
        return False

    try:
        img = Image.open(img_path).convert("RGB")
        w, h = img.size
        pixels = img.load()
        print(f"Loaded {img_path} size: {w}x{h}")
    except Exception as e:
        print(f"Error loading image: {e}")
        return False

    # Setup configurations
    channel_permutations = get_channel_permutations()
    bit_orders = ['msb_to_lsb', 'lsb_to_msb']  # within the 4 LSBs of a channel
    traversals = create_traversal_functions(w, h)

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    total_runs = len(channel_permutations) * len(bit_orders) * len(traversals)
    print(f"Configurations to try: {total_runs}")

    # Iterate all configs and write binary files
    run_count = 0
    for ch_perm in channel_permutations:
        for bit_order in bit_orders:
            for tname, tfunc in traversals.items():
                run_count += 1
                print(f"Processing config {run_count}/{total_runs}: {ch_perm} {bit_order} {tname}")
                
                # build bits
                bits = []
                for (r, c) in tfunc():
                    pixel = pixels[c, r]  # PIL uses (x,y) -> (col,row)
                    bits.extend(extract_bits_for_pixel(pixel, ch_perm, bit_order))
                data = bits_to_bytes(bits)
                
                # Write binary file
                fname_base = f"extracted_ch{''.join(ch_perm)}_bo{bit_order}_{tname}"
                bin_file = os.path.join(output_dir, f"{fname_base}.bin")
                xxd_file = os.path.join(output_dir, f"{fname_base}.xxd")
                
                with open(bin_file, 'wb') as f:
                    f.write(data)
                
                # Generate xxd output
                try:
                    with open(xxd_file, 'w') as f:
                        subprocess.run(['xxd', bin_file], stdout=f, check=True)
                    print(f"  -> Saved {bin_file} and {xxd_file}")
                except subprocess.CalledProcessError as e:
                    print(f"  -> Error running xxd on {bin_file}: {e}")

    print(f"\nAll binary files and xxd outputs saved in: {output_dir}")
    print("You can now explore the xxd files to find hidden data patterns")
    return True


def main():
    """Main function with argument parsing"""
    parser = argparse.ArgumentParser(description='Extract LSB data from image using systematic approach')
    parser.add_argument('image_path', help='Path to the image file to analyze')
    parser.add_argument('-o', '--output-dir', default='steg_outputs', 
                       help='Output directory for results (default: steg_outputs)')
    args = parser.parse_args()

    success = process_image(args.image_path, args.output_dir)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
