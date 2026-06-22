import sys
import os
from pathlib import Path

def convert_trace_to_bits(trace_content, dot_mapping='0'):
    """
    Convert trace characters to binary string.
    
    Args:
        trace_content: String containing '.' and '-' characters
        dot_mapping: '0' if dots represent 0 bits, '1' if dots represent 1 bits
    
    Returns:
        Binary string representation of the trace
    """
    dot_bit = dot_mapping
    dash_bit = '1' if dot_mapping == '0' else '0'
    
    return ''.join(
        dot_bit if char == '.' 
        else dash_bit if char == '-' 
        else '?' 
        for char in trace_content
    )

def bits_to_bytes_with_offset(bit_string, offset=0):
    """
    Convert binary string to bytes starting from given offset.
    
    Args:
        bit_string: String of '0' and '1' characters
        offset: Number of bits to skip from the beginning
    
    Returns:
        bytes object from the bit string
    """
    shifted_bits = bit_string[offset:]
    
    # Pad to make length multiple of 8
    remainder = len(shifted_bits) % 8
    if remainder != 0:
        shifted_bits = shifted_bits + '0' * (8 - remainder)
    
    # Convert each 8-bit chunk to a byte
    return bytes(
        int(shifted_bits[i:i+8], 2) 
        for i in range(0, len(shifted_bits), 8)
    )

def is_printable_text(byte_data):
    """
    Check if byte data contains printable ASCII characters.
    
    Args:
        byte_data: bytes object to check
    
    Returns:
        True if all bytes are printable ASCII or common whitespace
    """
    return all(
        32 <= byte_value < 127 or byte_value in (9, 10, 13) 
        for byte_value in byte_data
    )


def analyze_offset_combinations(bit_string, output_lines):
    """
    Analyze different byte offset combinations and format results.
    
    Args:
        bit_string: Binary string to analyze
        output_lines: List to append formatted results to
    """
    output_lines.append(f"Bit string length: {len(bit_string)}")
    output_lines.append("-" * 80)
    
    for offset in range(8):
        try:
            byte_data = bits_to_bytes_with_offset(bit_string, offset)
            
            # Try to decode as UTF-8 text
            try:
                decoded_text = byte_data.decode('utf-8', errors='replace')
            except Exception:
                decoded_text = str(byte_data)
            
            # Check if the data looks like readable text
            is_readable = is_printable_text(byte_data)
            
            # Format the output
            sample_text = decoded_text[:80]
            hex_sample = byte_data[:32].hex()
            
            output_lines.append(f"Offset {offset}:")
            output_lines.append(f"  Sample text: {sample_text!r}")
            output_lines.append(f"  Is printable: {is_readable}")
            output_lines.append(f"  Hex sample:  {hex_sample}")
            output_lines.append("")
            
        except Exception as error:
            output_lines.append(f"Offset {offset}: Error - {error}")
            output_lines.append("")

def main():
    """Main function to process trace file and generate offset analysis."""
    if len(sys.argv) < 2:
        print("Usage: search_offsets.py <tracefile>")
        print("Analyzes binary trace files with different bit mappings and byte offsets")
        sys.exit(1)
    
    input_file = sys.argv[1]
    
    # Generate output filename
    input_path = Path(input_file)
    output_file = input_path.stem + "_offsets.txt"
    
    try:
        # Read the trace file
        with open(input_file, 'r') as file:
            trace_content = file.read().strip()
        
        output_lines = []
        output_lines.append("Binary Trace Offset Analysis")
        output_lines.append(f"Input file: {input_file}")
        output_lines.append(f"Trace length: {len(trace_content)} characters")
        output_lines.append("=" * 80)
        output_lines.append("")
        
        # Analyze both dot mapping interpretations
        dot_mappings = [
            ('0', "Dots represent 0 bits, dashes represent 1 bits"),
            ('1', "Dots represent 1 bits, dashes represent 0 bits")
        ]
        
        for dot_value, description in dot_mappings:
            output_lines.append(f"MAPPING: {description}")
            output_lines.append("=" * 80)
            
            # Convert trace to binary string
            binary_string = convert_trace_to_bits(trace_content, dot_value)
            
            # Analyze different byte offsets
            analyze_offset_combinations(binary_string, output_lines)
            
            output_lines.append("")
        
        # Write results to file
        with open(output_file, 'w') as file:
            file.write('\n'.join(output_lines))
        
        print(f"Analysis complete! Results written to: {output_file}")
        print(f"Analyzed {len(trace_content)} characters with 2 mappings and 8 offsets each")
        
    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found")
        sys.exit(1)
    except Exception as error:
        print(f"Error processing file: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
