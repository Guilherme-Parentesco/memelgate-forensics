
# Forensic Toolset Cheat Sheet - File & Filesystem Forensics (Simple -> Advanced)

**Purpose:** quick-reference guide for tools commonly used in file, steganography and filesystem forensics. Each entry contains a short description, typical example commands, and notes on interpreting the output or pitfalls to watch for. Use this as a starting point when analysing disk images, files and hidden content (lab2 context).

---
## Forensic best-practices (short)
- **Never work on the original media**: always create a forensic image (bit-by-bit) and work on a copy.
- **Hash originals and copies**: use SHA-256 and keep hashes in your chain-of-custody notes. Example: `sha256sum image.dd`.
- **Record commands & environment**: store terminal history and a README describing the tool versions used.
- **Mount read-only**: `mount -o ro,loop,offset=$BYTES image.dd /mnt/point` to avoid accidental writes.
- **Note timestamp adjustments**: if instructed (lab2), adjust timestamps consistently when reconstructing timelines.

---
## 1. Acquisition & hashing (simple -> essential)
### `dd`, `dcfldd`, `dc3dd`
**What:** Bit-for-bit imaging tools. `dd` is standard; `dcfldd`/`dc3dd` add hashing and verbosity.
**Example:**
```bash
# basic image (read-only source)
dd if=/dev/sdb of=/mnt/forensics/image.dd bs=4M conv=sync,noerror status=progress
# dcfldd with hash on the fly
dcfldd if=/dev/sdb of=/mnt/forensics/image.dd hash=sha256 hashlog=image.sha256
```
**Output/Notes:** `dcfldd` prints progress and can write a SHA-256 hash; `dd` does not by default. Always verify `sha256sum image.dd` against your hashlog.

### `ewf-tools` (`ewfacquire`, `ewfinfo`, `ewfhash`)
**What:** Work with EnCase E01 evidence files.
**Example:**
```bash
ewfinfo evidence.E01
ewfmount evidence.E01 /mnt/ewf
```
**Output/Notes:** `ewfinfo` shows metadata (case, examiner, compression). Use `ewfmount` to access E01 as a block device.

### `sha256sum`, `md5sum`, `hashdeep`
**What:** compute/compare cryptographic hashes.
**Example:**
```bash
sha256sum image.dd > image.sha256
hashdeep -r /evidence/dir -a -v > hashes_all.txt
```
**Output/Notes:** `hashdeep` can recursively check many hashes and report mismatches/duplicates. Use SHA-256 over MD5 when possible.

---
## 2. File identification & quick inspection (simple -> high-value)
### `file`
**What:** identifies file types from magic numbers.
**Example:**
```bash
file suspicious.bin
# Output example:
# suspicious.bin: PNG image data, 800 x 600, 8-bit/color RGB, non-interlaced
```
**Notes:** Useful first step; does not guarantee the file is not tampered/encoded.

### `hexdump -C` / `xxd`
**What:** hex + ASCII dump of file bytes.
**Example:**
```bash
hexdump -C file | head -n 10
xxd file | head -n 8
```
**Output/Notes:** Look for magic headers (e.g., `%PDF-`, `\xff\xd8\xff` for JPEG, `IHDR` for PNG). Helpful to discover hidden headers or appended content.

### `strings`
**What:** extract readable ASCII/UTF-8 sequences from binaries.
**Example:**
```bash
strings -n 8 image.jpg | head
```
**Output/Notes:** `-n 8` filters to strings ≥8 chars. Good for finding passwords, URLs, XMP, base64 segments, or embedded text. Beware false positives - corroborate with other evidence.

### `exiftool`
**What:** read and write metadata from images, PDFs, office docs.
**Example:**
```bash
exiftool image.png
exiftool -UserComment image.tiff
```
**Output/Notes:** Returns EXIF, IPTC, XMP tags. Useful for timestamps, authors, or suspicious `UserComment` fields (as in lab1).

---
## 3. Steganalysis & image/audio inspection (simple -> specialised)
### `zsteg` (PNG-focused)
**What:** detect/extract hidden data in PNG using LSB and other techniques.
**Example:**
```bash
zsteg -a fst-gang.png
# or extract a discovered channel
zsteg -E b3,rgb,lsb,xy fst-gang.png > hidden.png
```
**Output/Notes:** `-a` runs many tests; results show candidates (e.g., `b3,rgb,lsb,xy`). Follow-up extraction often reconstructs embedded PNGs or text.

### `stegsolve` (Java GUI)
**What:** visualize bitplanes, color channels, filters and detect anomalies.
**Example:** open image in GUI -> cycle through bitplanes / channel blends.
**Output/Notes:** Great for visual inspection; can reveal LSB patterns and hidden images.

### `steghide`
**What:** tool to embed/extract data into/from JPEG/WAV with a passphrase.
**Example:**
```bash
steghide extract -sf image.jpg -xf secret.pdf
```
**Output/Notes:** Requires passphrase; use wordlists+John/hashcat if you suspect weak passphrases.

### `binwalk`
**What:** scan binary files for embedded file signatures and extract them.
**Example:**
```bash
binwalk -e Modern_Cars.pdf
# Output shows embedded JPEGs or custom headers
```
**Output/Notes:** `-e` extracts matched files to `_Modern_Cars.pdf.extracted/`. Great for PDFs or firmware images with appended files.

### `sox`, `audacity`, `sonic-visualiser`
**What:** audio inspection & spectrogram analysis (steg in audio).
**Example:**
```bash
sox suspect.wav -n spectrogram -o spec.png
```
**Output/Notes:** Look for patterns in spectrograms; some audio stego hides data visually in frequency/time bins.

---
## 4. Archive cracking & encoded data (intermediate)
### `zip2john` + `john` (John the Ripper)
**What:** extract zip password hash and crack it with wordlists / rules.
**Example:**
```bash
zip2john myzip.zip > hash.txt
john --wordlist=/usr/share/wordlists/rockyou.txt --rules hash.txt
```
**Output/Notes:** `zip2john` writes a hash `john` understands. `--rules` instructs John to apply transformations (case flips, l33t substitution, suffix/prefix) to increase chances against natural-language passwords. Successful crack prints the password on screen.

### `7z2hashcat` / `hashcat`
**What:** extract hashes for 7z/rar and use GPU-accelerated cracking with hashcat.
**Example:** use format-specific extractor + `hashcat -m <mode>`.
**Notes:** More advanced and faster on GPUs. Keep resource/time constraints in mind.

### `base64`, `xxd -r -p`
**What:** decode base64/hex dumps discovered in `strings` output.
**Example:**
```bash
head -n 1 steghide_strings.txt | base64 -d > hidden_output.bin
xxd -r -p hex.txt > file.bin
```
**Notes:** Often used after `strings` exposes encoded payloads.

---
## 5. Filesystem forensics - The Sleuth Kit (intermediate -> essential)
> TSK tools are crucial for analyzing disk images and reconstructing filenames/inodes/timestamps.

### `mmls` (mm == "Media Management")
**What:** print partition table with sector offsets.
**Example:**
```bash
mmls disk_image.dd
# Output: shows partition slots, start sector, end sector, description
```
**Notes:** Use the start-sector to compute byte offset: `offset_bytes = start_sector * 512` (unless otherwise specified).

### `fsstat` (fs == "FileSystem")
**What:** filesystem metadata and parameters for a partition offset.
**Example:**
```bash
fsstat -o 10260 disk_image.dd
```
**Output/Notes:** Gives block size, inode info, and filesystem type useful for carving and mounting.

### `fls` (f == Human Interface/File Layer)
**What:** list file names and deleted entries in a filesystem.
**Example:**
```bash
fls -o 10260 image.dd         # list root
fls -o 10260 image.dd -Frd   # recursive, show only deleted entries
```
**Output/Notes:** Output lines like `r/r 1042: .bash_history` or `r/r * 2139: /root/lrkn.tgz` (`*` = deleted). Use to find orphan files and deleted entries.

### `istat` (i == Metadata/"Inode" Layer)
**What:** show inode metadata and block pointers for an inode number.
**Example:**
```bash
istat -o 10260 image.dd 2139
```
**Output/Notes:** Shows created/modified/accessed timestamps and direct/indirect blocks for recovery.

### `icat` (i == Metadata/"Inode" Layer)
**What:** extract file contents using inode number (works even when file deleted and inode still points to data).
**Example:**
```bash
icat -o 10260 image.dd 2139 > recovered.tgz
```
**Output/Notes:** The output is a byte-for-byte copy of the data blocks associated with the inode. Verify with `file` and `sha256sum` afterwards.

### `ffind` (f == Human Interface/"File Layer")
**What:** list all file names associated with an inode
**Example:**
```bash
ffind -o 10260 -a image.dd 2139
```
**Notes:** Useful when the same inode had multiple filenames (moved / renamed).

### `blkls`
**What:** list unallocated blocks (useful as input to carve tools such as Scalpel).
**Example:**
```bash
blkls -o 104448 image.dd > home.blkls
scalpel -c scalpel.conf -o scalpel_out -O home.blkls
```
**Output/Notes:** `blkls` outputs contiguous unallocated blocks - feed to carving tools to reduce false-positives.

---
## 6. File carving tools (intermediate)
### `scalpel`
**What:** file carver using header/footer definitions (configurable).
**Example:**
```bash
scalpel -c scalpel.conf -o scalpel_out -O home.blkls
```
**Output/Notes:** Carved files are placed in `scalpel_out/`. Check `audit.txt` for offsets and lengths. Tune `scalpel.conf` headers for custom file types.

### `foremost`
**What:** automated carving with built-in header/footer signatures.
**Example:**
```bash
foremost -i home.blkls -o foremost_out
```
**Output/Notes:** Similar to Scalpel; sometimes compares differently; try both to maximize recovery.

### `photorec` (TestDisk suite)
**What:** recover files by signature; user-friendly interactive options.
**Example:** run `photorec image.dd` and follow dialogs.
**Notes:** Good for large recoveries; defaults are safe but produce many files - post-filtering needed.

---
## 7. Timeline & logs (intermediate -> advanced)
### `mactime` (TSK)
**What:** build an investigative timeline from filesystem metadata (MAC times).
**Example:**
```bash
fls -o 10260 -m / image.dd > bodyfile
mactime -b bodyfile > timeline.csv
```
**Output/Notes:** `bodyfile` -> `mactime` builds CSV of events. Beware: MAC times can be intentionally modified or unreliable; corroborate with file contents.

### `plaso` / `log2timeline`
**What:** parse OS/application logs into a centralized timeline.
**Example:**
```bash
log2timeline.py plaso.dump disk_image.dd
pinfo.py plaso.dump
psort.py -o L2tcsv plaso.dump > timeline.csv
```
**Output/Notes:** Produces richer timelines (browser history, Windows events, etc.). Powerful but heavy; requires more resources.

---
## 8. Database / Document analysis (intermediate)
### `sqlite3`
**What:** inspect and query SQLite databases extracted from artifacts.
**Example:**
```bash
sqlite3 database.sqlite "SELECT * FROM transactions WHERE date='2025-08-15';"
sqlite3 database.sqlite .tables
```
**Output/Notes:** Use `PRAGMA integrity_check;` to verify DB integrity. Export tables as CSV for reporting.

### `pdftotext`, `pdfinfo`, `pdfid`, `pdf-parser.py` (Didier Stevens)
**What:** examine and extract content from PDFs, check for JavaScript/embedded files.
**Example:**
```bash
pdfinfo Modern_Cars.pdf
pdftotext Modern_Cars.pdf Modern_Cars.txt
python pdf-parser.py -s /Root Modern_Cars.pdf
```
**Output/Notes:** `pdf-parser.py` helps find embedded files/streams and possible obfuscation.

---
## 9. Network & host logs (intermediate)
### `tcpdump`, `tshark`, `wireshark`
**What:** capture and analyze network traffic / PCAPs.
**Example:**
```bash
tcpdump -r capture.pcap -n -tttt 'port 80'
tshark -r capture.pcap -Y 'http.request' -T fields -e http.host -e http.request.uri
```
**Output/Notes:** Use `tshark` to extract fields quickly; Wireshark GUI helps visually inspect requests/responses (e.g., POST to `/login`).

### `ss`, `netstat`, `journalctl`, `/var/log/*`
**What:** examine running connections and system logs on seized machines (when live).
**Notes:** On images, parse `journal` or `/var/log` files for installation, cron jobs, or process launches.

---
## 10. Memory & malware analysis (advanced)
### `volatility`, `rekall`
**What:** analyze RAM captures for running processes, network connections, loaded modules, and artifacts not on disk.
**Example:**
```bash
volatility -f memory.raw imageinfo
volatility -f memory.raw --profile=Linux... pslist
```
**Output/Notes:** Requires correct profile selection; can reveal vaults, in-memory decryption keys or deleted artifacts.

### `ghidra`, `radare2`, `strings`, `ltrace`, `strace`
**What:** reverse-engineer suspicious binaries (ELF/PE), inspect behavior (dynamic/tracing).
**Notes:** Use when you find an unknown binary (e.g., `steghide` file with `ELF` header).

---
## 11. Git / code provenance & quick triage
### `git`, `grep`, `sed`, `awk`
**What:** inspect `.git` directories, commit history, and author metadata.
**Example:**
```bash
cat .git/config
git log --pretty=fuller --author="MuskyBoi"
git show <commit_hash>
```
**Output/Notes:** `.git/config` can reveal remote repos and author emails. `git log` shows commits, dates, and origin - excellent for attribution when available (as in lab1).

---
## 12. Useful Helpers & tips (short list)
- `find /mnt/loop -type f -exec file {} \; | grep -i pdf` - locate PDFs quickly.
- `xxd file | head -n 3` - quick magic check.
- `grep -R "password" -n ./extracted` - search extracted dirs for likely strings.
- `python3 -c 'import base64,sys;print(base64.b64decode(sys.stdin.read()))'` - inline base64 decode.
- For automating repetitive tasks (LSB brute-force extraction across permutations), write a Python script using `Pillow` to read pixel channels and build bitstreams.

---
## 13. Suggested workflow for lab2 (practical)
1. **Image verification**: compute/record SHA-256 of both `johnny.tar.gz` and `backup.tar.gz` and the extracted images.  
2. **Partition & filesystem discovery**: use `mmls` -> choose partition offset.  
3. **List files & deleted entries**: `fls` (recursive), filter suspicious paths (web server directories, `~/.git`, logs).  
4. **Recover candidate files**: `istat` -> `icat` to extract suspicious inodes, `binwalk` on suspicious binaries/PDFs.  
5. **Carve unallocated data**: `blkls` -> `scalpel`/`foremost` for additional hidden artifacts.  
6. **Search for provenance**: grep for `.git`, `ssh`, `aws`, `INE` strings; look at `.git/config`, check for `git` user/email.  
7. **Crack archives / decode payloads**: `zip2john`/`john`, base64/xxd decodes.  
8. **Correlate**: build timeline with `fls` -> `mactime` and cross-reference DB entries (sqlite) with messages (WhatsApp screenshot) and web logs.  
9. **Document**: save outputs, generate hashes, and prepare the evidence bundle and timeline CSV for reporting.

---
## 14. References & further reading (tools & docs)
- The Sleuth Kit (TSK): `mmls`, `fls`, `istat`, `icat`, `ffind` (man pages)  
- `binwalk` docs, `zsteg` README, `steghide` manual  
- John the Ripper / Hashcat documentation for cracking strategies (wordlists, rules)  
- `scalpel` and `foremost` manuals for carving options  
- `exiftool` documentation for XMP/EXIF fields


