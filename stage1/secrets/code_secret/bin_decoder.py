#!/usr/bin/env python3
import sys
import argparse
from pathlib import Path

def convert_trace_to_bytes(trace_content, dot_char=".", dash_char="-", bit_offset=0):
    """
    Convert dot/dash trace string to bytes.
    
    Args:
        trace_content: String containing dots and dashes
        dot_char: Character representing 0 bits (default: '.')
        dash_char: Character representing 1 bits (default: '-')
        bit_offset: Number of bits to skip from the beginning
    
    Returns:
        bytearray containing the decoded bytes
    """
    # Convert dots and dashes to binary string
    binary_string = trace_content.replace(dot_char, "0").replace(dash_char, "1")

    # Apply bit offset by skipping initial bits
    binary_string = binary_string[bit_offset:]

    # Pad to make length multiple of 8 bits
    padding_needed = (8 - len(binary_string) % 8) % 8
    binary_string = binary_string + "0" * padding_needed

    # Convert each 8-bit group to a byte
    decoded_bytes = bytearray()
    for i in range(0, len(binary_string), 8):
        byte_value = int(binary_string[i:i+8], 2)
        decoded_bytes.append(byte_value)
    
    return decoded_bytes

def generate_byte_preview(byte_data, preview_length=64):
    """
    Generate a readable preview of byte data showing both hex and ASCII.
    
    Args:
        byte_data: bytes or bytearray to preview
        preview_length: Number of bytes to include in preview
    
    Returns:
        Formatted string with hex and ASCII representation
    """
    preview_data = byte_data[:preview_length]
    
    # Generate hex representation
    hex_representation = preview_data.hex()
    
    # Generate ASCII representation (printable chars only)
    ascii_representation = "".join([
        chr(byte_val) if 32 <= byte_val < 127 else "." 
        for byte_val in preview_data
    ])
    
    return f"HEX: {hex_representation}\nASC: {ascii_representation}"

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Decode binary trace files (dots/dashes) to binary data",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 bin_decoder.py input.txt --offset 0
  python3 bin_decoder.py trace.txt --offset 4 --dot-char . --dash-char -
        """
    )
    
    parser.add_argument(
        "input_file", 
        help="Input file containing dot/dash trace data"
    )
    parser.add_argument(
        "--offset", 
        type=int, 
        default=0,
        help="Number of bits to skip from beginning (default: 0)"
    )
    parser.add_argument(
        "--dot-char", 
        default=".",
        help="Character representing 0 bits (default: '.')"
    )
    parser.add_argument(
        "--dash-char", 
        default="-",
        help="Character representing 1 bits (default: '-')"
    )
    parser.add_argument(
        "--preview-length", 
        type=int, 
        default=128,
        help="Number of bytes to show in preview (default: 128)"
    )
    
    return parser.parse_args()


def main():
    """Main function to decode binary trace files."""
    args = parse_arguments()
    
    input_file = args.input_file
    input_path = Path(input_file)
    
    # Generate output filename: input_filename_decoded.bin
    output_file = input_path.stem + "_decoded.bin"
    
    try:
        # Read the input trace file
        with open(input_file, "r") as file:
            trace_data = file.read().strip()
        
        print(f"Reading trace file: {input_file}")
        print(f"Trace length: {len(trace_data)} characters")
        print(f"Bit offset: {args.offset}")
        print(f"Dot character: '{args.dot_char}' (represents 0)")
        print(f"Dash character: '{args.dash_char}' (represents 1)")
        print("-" * 50)
        
        # Convert trace to bytes
        decoded_data = convert_trace_to_bytes(
            trace_data, 
            dot_char=args.dot_char,
            dash_char=args.dash_char,
            bit_offset=args.offset
        )
        
        # Write decoded data to output file
        with open(output_file, "wb") as file:
            file.write(decoded_data)
        
        # Display results
        print(f"Successfully decoded {len(decoded_data)} bytes")
        print(f"Output written to: {output_file}")
        print("-" * 50)
        print("Data preview:")
        print(generate_byte_preview(decoded_data, args.preview_length))
        
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found")
        sys.exit(1)
    except Exception as error:
        print(f"Error processing file: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
