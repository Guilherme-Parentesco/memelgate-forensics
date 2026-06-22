# Commands Cheat Sheet

## Table of Contents

1. [hexdump](#hexdump-with-head-or-tail)
2. [xxd](#xxd)
3. [file](#file)
4. [strings](#strings-with-grep)
5. [John the Ripper](#john-the-ripper-with-zip2john-and-wordlists)
6. [Document Decryption](#document-decryption)
7. [exiftool](#exiftool)
8. [binwalk](#binwalk)
9. [zlib-flate](#zlib-flate)
10. [dd](#dd)
11. [foremost](#foremost)
12. [zsteg](#zsteg)
13. [dirb](#dirb)

---

## `hexdump` (with `head` or `tail`)

**Tools:**
* `hexdump -C` - canonical hex+ASCII display
* `head -n 20` - view the first 20 lines of output
* `tail -n 20` - view the last 20 lines of output

**When to use:**
* Find out what kind of file you’re dealing with.
* When a file has no extension (`sd-transfer-test` in the tutorial).
* When you suspect a file’s extension has been tampered with (e.g., a `.jpg` that is actually a `.zip`).
* To check for hidden data appended to the end of files.

**Example:**
A suspicious file named `report.pdf` might actually be an executable if its magic number matches `.exe`. Detecting this early can prevent executing malware.

**Where to find file signatures (magic numbers):**
* [Wikipedia: List of file signatures](https://en.wikipedia.org/wiki/List_of_file_signatures)

**Example command:**
```bash
$ hexdump -C report.pdf | head -n 20
```

---

## `xxd`

**Tools:**
* `xxd` - make a hex dump or do the reverse
* `head` - view the first few lines of output
* `tail` - view the last few lines of output
* `|` - pipe output to another command
* `>` - redirect output to a file
* `| less` - view output one screen at a time
* `| grep <keyword>` - search for specific keywords in the output

**When to use:**
* To inspect the raw byte content of a file.
* When you need to analyze or modify binary files.
* To identify hidden data or patterns within a file.
* To verify file integrity by comparing hex dumps.

**Example:**
Using `xxd` on a file named `image.png` can reveal if there’s any hidden data appended after the PNG footer, which might indicate steganography.

**Example command:**
```bash
$ xxd image.png | head
```

---

## `file`

**Tools:**
* `file` - determine file type

**When to use:**
* To quickly identify the type of a file based on its content rather than its extension.
* When you encounter files with unknown or misleading extensions.
* To verify if a file is corrupted or mislabeled.

**Example:**
Running `file unknownfile.txt` might reveal it’s actually a PNG image, not a text file as its `.txt` extension suggests.

**Example command:**
```bash
$ file unknownfile.txt
```

---

## `strings` (with `grep`)

**Tools:**
* `strings`
* `grep`

**Purpose:**
This method extracts sequences of printable ASCII characters from binary files. Since attackers often hide clues, metadata, or even entire messages inside media files, strings analysis can expose them.

**When to use:**
* When analyzing images, videos, or executables for embedded messages.
* As a first step in steganalysis before moving to more advanced methods.
* To quickly spot suspicious keywords like `password`, `secret`, or URLs.

**Example:**
Running `strings cat.jpg | grep password` might reveal a hidden plaintext password tucked inside an image.

**Example command:**
```bash
$ strings cat.jpg | grep password
```

---

## John the Ripper (with `zip2john` and wordlists)

**Tools:**
* `zip2john` - extracts password hashes from ZIP files
* `john` - John the Ripper password cracker
* Wordlists (e.g., `rockyou.txt`)

**Purpose:**
When protected files (like ZIPs) use weak or predictable passwords, John the Ripper can brute-force or wordlist-crack them.

**When to use:**
* To access password-protected archives obtained during an investigation.
* To test the strength of user-chosen passwords in a security audit.
* When you’ve obtained the password hash but not the plaintext password.

### The Procedure Step-by-Step
#### **Step 1: Extract the password hash**

```bash
$ zip2john protected.zip > hash.txt
```

#### **Step 2: Run John in a cracking mode**

```bash
$ john --incremental hash.txt # Brute-force mode (may take a long time)
```
```bash
$ john --wordlist=/usr/share/wordlists/rockyou.txt hash.txt # Wordlist mode (faster if password is common)
```

#### **Step 3: Retrieve the cracked password**

```bash
$ john --show hash.txt
```

---

## Document Decryption

**Tools:**
* `xxd` - hex dump to inspect file contents
* `python3` - for custom decoding scripts
* `hURL` - command-line URL encoder/decoder
* [Encoding reference lists](https://en.wikipedia.org/wiki/Binary-to-text_encoding) (e.g., Base64, Base58, URL encoding, ROT13)

**Purpose:**
Sometimes files aren’t encrypted but *encoded* in another representation, making them unreadable at first glance. Recognizing encoding patterns allows decoding back to the original content.

**When to use:**
* When a file appears corrupted or mislabeled (e.g., `broken.pdf` looking like text).
* When text appears as random characters but matches known encoding alphabets.
* To recover original data hidden behind simple transformations.

**Example:**
A suspicious PDF may start with `JVBERi0xLjQK...`, which is clearly Base64. Decoding it may restore a valid PDF.

### **Goal**

Check if `broken.pdf` is really a PDF, figure out if it was encoded in some way, and then **decode it back to its original form**.

#### Step 1: Verify the file type

```bash
$ file broken.pdf
```

#### Step 2: Inspect the first bytes

```bash
$ xxd broken.pdf | head
```

#### Step 3: Identify the encoding

Compare the file contents against common encodings.

#### Step 4: Decode the contents

Example:
```bash
hURL -u -s –nocolor -f broken.pdf > fixed.pdf
```

---

## `exiftool`

**Tools:**
* `exiftool` - read and write metadata in files

**When to use:**
* To view metadata of images, documents, or other files. (xml)
* To extract hidden information like GPS coordinates, camera details, timestamps, author info, etc.
* To check for any suspicious or unexpected metadata that might indicate tampering.

**Example:**
```bash
$ exiftool image.jpg # View all metadata
```
```bash
$ exiftool -x image.jpg # View metadata in XML format
```

---

## `binwalk`

**Tools:**
* `binwalk` - analyze and extract embedded files and data from binary files

**When to use:**
* When you have a file with no extension and you want to see if it contains embedded files or data.
* To analyze firmware images, executables, or any binary blobs for hidden content.
* To extract embedded files automatically.

**Example:**
```bash
$ binwalk sd-transfer-test # Analyze the file
```
```bash
$ binwalk -e sd-transfer-test # Extract embedded files
```

---

## `zlib-flate`

**Tools:**
* `zlib-flate` - compress or decompress files using zlib

**When to use:**
* When you have a file that is compressed with zlib and you want to decompress it.
* To handle files that use zlib compression, such as certain image formats or network protocols.

**Example:**
```bash
$ zlib-flate -uncompress < sd-transfer-test > output
```

---

## `dd`

**Tools:**
* `dd` - convert and copy files

**When to use:**
* When you want to split a file into parts based on byte offsets.
* To extract specific sections of a file for further analysis.
* To create disk images or clone drives.

**Example:**
```bash
$ dd if=sd-transfer-test of=part1 bs=1 count=512
$ dd if=sd-transfer-test of=part2 bs=1 skip=512 count=512
``` 
 - `if=` is input file,
 - `of=` is output file, 
 - `bs=` is block size (in bytes), what this does specifically is how many bytes to read/write at a time, so if you set `bs=1`, it reads/writes one byte at a time, if you set `bs=512`, it reads/writes 512 bytes at a time, and the difference is performance, larger block sizes are generally faster because they reduce the number of read/write operations, but for precise control over byte offsets, smaller block sizes like `1` byte are used.
 - `count=` is how many blocks to copy, 
 - `skip=` is how many blocks to skip from the start.
So in the folloowing output:
```bash
> binwalk Modern_Cars.pdf

DECIMAL       HEXADECIMAL     DESCRIPTION
--------------------------------------------------------------------------------
0             0x0             PDF document, version: "1.4"
311235        0x4BFC3         JPEG image data, JFIF standard 1.02
323180        0x4EE6C         JPEG image data, JFIF standard 1.02
333680        0x51770         JPEG image data, JFIF standard 1.02
```
If you wanted to extract the first JPEG image starting at offset `311235` (0x4BFC3) and ending before the next one at `323180` (0x4EE6C), you could do:
```bash
dd if=Modern_Cars.pdf of=image1.jpg bs=1 skip=311235 count=11845
```
The rule for this is: `count = next_offset - current_offset`

---

## `foremost`

**Tools:**
* `foremost` - recover files based on their headers, footers, and internal data

**When to use:**
* When you have a file with no extension and you want to recover files hidden inside it.
* To recover deleted files from disk images or raw data dumps.
* To extract files based on known file signatures.

**Example:**
```bash
$ foremost -i sd-transfer-test # Recover files from the input file
```

---

## `zsteg`

**Tools:**
* `zsteg` - detect steganography in images, by color channels

**When to use:**
* When you suspect an image file may contain hidden data.
* To analyze images for steganographic content.
* To extract hidden messages or files embedded within images.

**Example:**
```bash
$ zsteg image.png # Analyze the image for hidden data
$ zsteg -E <method> image.png # Extract hidden data using a specific method
```

**Warning:** `zsteg` might not work on some use cases, so if it fails, try `steghide` or `steghide extract -sf <image>`. Otherwise it could be better to create a custom script to extract the hidden data (e.g., our project, where we needed to explore the color channels manually, the orientations of the message, the number of LSBs used, etc.).

---

## `dirb`

**Tools:**
* `dirb` - web content scanner, to find hidden files and directories on a web server

**When to use:**
* When you want to discover hidden files or directories on a web server.
* To perform reconnaissance on a web application.
* To identify potential entry points for further investigation.

**Example:**
```bash
$ dirb http://example.com # Scan the website for hidden content
```