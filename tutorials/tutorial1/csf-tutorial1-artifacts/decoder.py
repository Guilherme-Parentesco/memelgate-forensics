import urllib.parse

# Read the whole file as text
with open("broken.pdf", "r") as f:
    data = f.read()

# URL-decode to a string
decoded_str = urllib.parse.unquote_to_bytes(data)

# Write raw bytes to fixed.pdf
with open("fixed.pdf", "wb") as f:
    f.write(decoded_str)

