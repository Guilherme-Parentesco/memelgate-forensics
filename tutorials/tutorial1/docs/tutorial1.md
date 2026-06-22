# Tutorial 1

## 1. Identifying Magic Numbers

**Tools:**

* `hexdump` (with `head` or `tail`)
* `file`

**Purpose:**
Magic numbers are unique byte sequences at the beginning (and sometimes the end) of files that identify their format. Since file extensions can be misleading or absent, examining magic numbers lets analysts determine the *true* type of a file.

**When to use:**

* When a file has no extension (`sd-transfer-test` in the tutorial).
* When you suspect a file’s extension has been tampered with (e.g., a `.jpg` that is actually a `.zip`).
* To check for hidden data appended to the end of files.

**Example:**
A suspicious file named `report.pdf` might actually be an executable if its magic number matches `.exe`. Detecting this early can prevent executing malware.

**Where to find file signatures:**
* [Wikipedia: List of file signatures](https://en.wikipedia.org/wiki/List_of_file_signatures)

![exercise](images/magic.png)
![wiki](images/magic-wiki.png)

---

## 2. Finding Readable Strings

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

![strings](images/strings.png)

---

## 3. Cracking Passwords

**Tools:**

* `John the Ripper` (with `zip2john`)
* Wordlists (e.g., `rockyou.txt`)

**Purpose:**
When protected files (like ZIPs) use weak or predictable passwords, John the Ripper can brute-force or wordlist-crack them.

**When to use:**

* To access password-protected archives obtained during an investigation.
* To test the strength of user-chosen passwords in a security audit.
* When you’ve obtained the password hash but not the plaintext password.

### What John the Ripper Does

John the Ripper (**JtR**) is a **password-cracking tool** that works by:

1. **Obtaining a password hash** (not the raw password).

   * When a file is password-protected (e.g., a `.zip`), it usually stores a hash of the password.
   * The hash allows the program to check whether an entered password is correct without storing the real password.
2. **Generating candidate passwords** (guesses).

   * These can come from brute force (trying all possible combinations) or from a wordlist (dictionary of common passwords).
3. **Hashing each candidate** with the same algorithm used in the file.

   * For every guess, John applies the same hash function.
4. **Comparing the generated hash** with the stored hash.

   * If they match -> the guessed password is correct.

This process repeats rapidly, testing millions of possible passwords per second depending on hardware and algorithm strength.

### The Procedure Step-by-Step

Using the tutorial example with `protected.zip`:

#### **Step 1: Extract the password hash**

John cannot work directly on the `.zip` file. It needs the password hash.

* A helper tool called **`zip2john`** reads the `.zip` file and extracts the hash.
* The output is saved to a file for John to use.

```bash
$ zip2john protected.zip > hash.txt
```

Now, `hash.txt` contains the encrypted hash of the password.


#### **Step 2: Run John in a cracking mode**

John has multiple modes. Two important ones are:

1. **Incremental Mode (Brute Force):**

   * John tries all possible character combinations (letters, digits, symbols).
   * This guarantees finding the password *eventually*, but it may take a very long time.

   Example:

   ```bash
   $ john --incremental hash.txt
   ```

   John will keep generating candidate passwords like `a`, `b`, `aa`, `ab`, `abc...`, hashing them, and checking if any match the hash from the ZIP.

2. **Wordlist Mode (Dictionary Attack):**

   * Instead of brute forcing, John tests passwords from a wordlist (e.g., `rockyou.txt`).
   * This is much faster for weak passwords that are commonly used.

   Example:

   ```bash
   $ john --wordlist=/usr/share/wordlists/rockyou.txt hash.txt
   ```

#### **Step 3: Monitor progress**

While John runs, it shows:

* The candidate passwords being tested.
* The speed (guesses per second).
* Whether any password was successfully cracked.

You can also interrupt and resume later.

#### **Step 4: Retrieve the cracked password**

If John finds the correct password, it will display it on screen, for example:

```
password123   (protected.zip)
```

You can also view cracked passwords later using:

```bash
$ john --show hash.txt
```

### Example Walkthrough

1. `zip2john protected.zip > hash.txt` -> get the hash.
2. `john --wordlist=/usr/share/wordlists/rockyou.txt hash.txt` -> try common passwords.
3. John compares hashes until it finds a match.
4. Once cracked, use the password to extract the files:

```bash
$ unzip protected.zip
```

---

## 4. Identifying Encodings

**Tools:**

* `file`
* `xxd` (hex dump tool)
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

Run the `file` command:

```bash
$ file broken.pdf
```

* If the output says *ASCII text* (instead of *PDF*), that means the file is **not actually a PDF** but some text representation (likely encoded).


#### Step 2: Inspect the first bytes

Run `xxd` (hex dump) to check the raw contents:

```bash
$ xxd broken.pdf | head
```

* A real PDF should start with the magic number:

```
25 50 44 46 2D   ->   %PDF-
```

* If you see something else that *resembles* it but doesn’t match exactly, it means the bytes have been **encoded**.

![broken-pdf](images/xxd.png)

#### Step 3: Identify the encoding

Compare the file contents against common encodings:

* **Base64** -> uses letters, digits, and `+ / =` at the end.
* **Base58** -> letters and digits but avoids similar-looking characters (no `0`, `O`, `I`, `l`).
* **URL encoding** -> `%20` for spaces.
* **Quoted-printable** -> uses `=20` for spaces.
* **ROT13** -> letters shifted 13 positions.

Your `broken.pdf` is **not Base64**. It’s actually **URL encoded (a.k.a. percent-encoding)**.

##### Why?

Look at the first bytes:

```
00000000: 2532 3550 4446 2d31 2e37 2530 4425 3041
           ^^^^
```

* `%25` = literal `%`
* So `2532 35` → `%25` → `%`
* Which means the file begins with `%PDF-1.7` (the correct PDF header).

In other words, every special character has been replaced with its URL-encoded representation (e.g., `%20` = space, `%0A` = newline, `%3C` = `<`).

#### Step 4: Decode the contents

Since this is URL encoding, you can decode it with **`xxd` + a decoding tool**, or using a simple Python script.

`decoder.py`

```python
import urllib.parse

# Read the whole file as text
with open("broken.pdf", "r") as f:
    data = f.read()

# URL-decode to a string
decoded_str = urllib.parse.unquote_to_bytes(data)

# Write raw bytes to fixed.pdf
with open("fixed.pdf", "wb") as f:
    f.write(decoded_str)
```

Run it:

```bash
$ python3 decoder.py
$ file fixed.pdf
```

##### OR JUST USE:

```bash
hURL -u -s –nocolor -f broken.pdf > fixed.pdf
```

You should now see:

![fixed](images/fixed.png)

And you’ll be able to open it.

![fixed-pdf](images/fixed-pdf.png)

## Bonus: Check file author

**```exiftool```**
![exiftool](images/exiftool.png)

**```exiftool xml```**
![exiftool-xml](images/exiftool-xml.png)