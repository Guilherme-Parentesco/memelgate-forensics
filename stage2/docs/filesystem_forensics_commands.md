
# Filesystem Forensics - Command Reference (Beginner -> Intermediate)

**Scope:** focused, practical command reference for filesystem and image forensics. Each command includes: *What it is*, *What it does / when to use it*, *Example*, *Interpreting output*, *Notes & tips*, and *Common pitfalls*. Use this as a hands‑on guide when working with disk images and filesystems.

---
## Table of contents
1. [Acquisition & image access](#1-acquisition--image-access)
2. [Partition discovery & mapping](#2-partition-discovery--mapping)
3. [Mounting images safely](#3-mounting-images-safely)
4. [Sleuth Kit (TSK) tools for filesystem analysis](#4-sleuth-kit-tsk-tools-for-filesystem-analysis)
5. [Low-level file extraction & inode inspection](#5-low-level-file-extraction--inode-inspection)
6. [Filesystem metadata & superblock tools](#6-filesystem-metadata--superblock-tools)
7. [File carving & recovery tools](#7-file-carving--recovery-tools)
8. [Helpful low-level inspection tools](#8-helpful-low-level-inspection-tools)
9. [NTFS-specific quick tools](#9-ntfs-specific-quick-tools)
10. [Timeline & event tools](#10-timeline--event-tools)
11. [Hashing & integrity](#11-hashing--integrity)
12. [Quick workflow example (putting commands in order)](#12-quick-workflow-example-putting-commands-in-order)

---
## 1. Acquisition & image access

### `dd`
- **What it is:** Standard Unix utility for copying raw data byte-for-byte.
- **What it does / when:** Create exact bitwise images of drives/partitions; also useful for extracting regions (by offset/length).
- **Example:**
```bash
# create forensic image from /dev/sdb
dd if=/dev/sdb of=/cases/host1/image.dd bs=4M conv=sync,noerror status=progress
# extract partition starting at offset 32256 bytes (for example)
dd if=image.dd of=part1.dd bs=1 skip=32256 count=1000000
```
- **Interpreting output:** `dd` prints bytes transferred; use `status=progress` to get ongoing progress. The image is a raw byte-for-byte copy.
- **Notes:** `conv=sync,noerror` keeps offsets consistent even if read errors occur. `dd` doesn't compute hashes - do a `sha256sum` afterwards. Avoid writing to the source device.

### `dcfldd`
- **What it is:** `dd` variant with built-in hashing and logging (forensics-friendly).
- **What it does / when:** Create images while generating MD5/SHA hashes and a log file.
- **Example:**
```bash
dcfldd if=/dev/sdb of=/cases/host1/image.dd hash=sha256 hashlog=/cases/host1/image.sha256
```
- **Interpreting output:** Prints progress; `image.sha256` contains the hash computed during imaging.
- **Notes:** Preferred in many forensic labs because it records hashing during acquisition.

### `ewfmount`, `ewfinfo`
- **What it is:** Tools for working with EnCase E01 evidence files.
- **What it does / when:** Mount .E01 (EWF) files as loops so they can be accessed as block devices; `ewfinfo` shows case metadata.
- **Example:**
```bash
ewfinfo evidence.E01
ewfmount evidence.E01 /mnt/ewf
ls /mnt/ewf  # now accessible as a block device
```
- **Interpreting output:** `ewfinfo` prints case fields (examiner, description). The mounted location behaves like a disk image; use other tools against it.
- **Notes:** Use `ewfmount` to avoid needing to convert E01 to raw first.

---
## 2. Partition discovery & mapping

### `fdisk -l` (or `parted -s print`)
- **What it is:** Partition table viewer.
- **What it does / when:** Lists partitions on a disk image or device; shows start sector and sizes.
- **Example:**
```bash
fdisk -l image.dd
# or for GPT use: parted image.dd unit B print
```
- **Interpreting output:** Shows `Device`, `Start`, `End`, `Sectors`, `Size`, `Id`, `Type`. Note the start sector for each partition - used to compute byte offset (`start * sector_size`) for mounting or TSK tools.
- **Notes:** Sector size usually 512 or 4096 - confirm. `mmls` (TSK) provides similar info in forensics format.

### `mmls` (Sleuth Kit)
- **What it is:** TSK tool to show partition layout and offsets (for forensic images).
- **What it does / when:** Print a clear partition table listing partitions and their sector offsets (useful for compute offsets used by TSK tools and `mount -o offset=`).
- **Example:**
```bash
mmls image.dd
```
- **Interpreting output:** Each line shows slot, start sector, length, description (e.g., NTFS, Linux). Use `Start * 512` -> byte offset for mounting.
- **Notes:** Output is forensic-friendly and preferred in reports to show exact offsets.

### `kpartx -av`
- **What it is:** Kernel tool to create device mappings of partitions in a disk image.
- **What it does / when:** Maps partitions inside image to `/dev/mapper/loopXpY`, convenient for mounting each partition without manual offset math.
- **Example:**
```bash
losetup --find --show image.dd     # returns /dev/loop0
kpartx -av /dev/loop0              # creates /dev/mapper/loop0p1, loop0p2...
mount /dev/mapper/loop0p1 /mnt/part1
```
- **Interpreting output:** `kpartx` prints created mappings; check `/dev/mapper` for entries.
- **Notes:** Use `kpartx -d` to remove mappings; `losetup -d /dev/loop0` to detach loop device.

---
## 3. Mounting images safely

### `losetup` + `mount -o ro,loop,offset=`
- **What it is:** Map raw image to loop device and mount filesystem read-only.
- **What it does / when:** Safely mount a partition of an image without writing to it.
- **Example:**
```bash
# compute offset: start_sector * 512
mount -o ro,loop,offset=32256 image.dd /mnt/target
# or with losetup
LOOP=$(losetup --find --show -o $OFFSET image.dd)
mount -o ro $LOOP /mnt/target
```
- **Interpreting output:** Mounted filesystem accessible under `/mnt/target`. Any file access is read-only.
- **Notes:** Always mount read-only during analysis. If using `mount` directly, ensure offset is correct or you'll mount the wrong filesystem or fail.

---
## 4. Sleuth Kit (TSK) tools for filesystem analysis

> The Sleuth Kit is central to filesystem forensics. These commands operate directly on raw images (use `-o` with partition start sector).

### `fls`
- **What it is:** List files and directories in a filesystem including deleted entries.
- **What it does / when:** Enumerate file metadata, including deleted files (useful for carving and timeline creation).
- **Example:**
```bash
fls -r -o 2048 image.dd > fls.txt
```
- **Interpreting output:** Lines look like:
```
r/r 128: $OrphanFiles
d/d 256: Documents
r/r * 512: secret.doc
```
Prefixes: `r` = file is resident, `d` = directory. `*` indicates deleted. After the prefix, `inode: filename` is shown. Use `fls -m /` to generate a bodyfile for `mactime`.
- **Notes:** The inode number is key for `istat`/`icat` operations. `-r` recurses. `-p` shows paths.

### `istat`
- **What it is:** Show detailed metadata for an inode.
- **What it does / when:** Inspect timestamps (MAC times), permissions, allocated blocks, and pointers for an inode number - crucial for timeline and recovery decisions.
- **Example:**
```bash
istat -o 2048 image.dd 512
```
- **Interpreting output:** Typical sections:
  - **Allocated/Type/Mode/UID/GID** - permissions and ownership.
  - **Size** - file size in bytes.  
  - **Timestamps:** `inode change`, `file modification (mtime)`, `access (atime)`, `creation (crtime)` (if supported).  
  - **Data Block Pointers** - direct/indirect blocks and their offsets.
- **Notes:** `istat` helps verify whether a file was modified at a given time and which blocks contain its data.

### `icat`
- **What it is:** Extract file contents by inode number.
- **What it does / when:** Recover file bytes from a filesystem image (even when file is deleted, if blocks remain intact -> except in EXT4).
- **Example:**
```bash
icat -o 2048 image.dd 512 > recovered.doc
```
- **Interpreting output:** `icat` writes the raw file content to stdout (redirect to a file). Verify recovered file with `file` and `sha256sum`.
- **Notes:** If the file is fragmented, `icat` follows block pointers; output may contain zeros if blocks are overwritten.

### `ffind`
- **What it is:** Find filenames referencing a specific inode number.
- **What it does / when:** Useful if an inode had multiple filenames or was moved/renamed; shows all paths associated with an inode.
- **Example:**
```bash
ffind -o 2048 image.dd 512
```
- **Interpreting output:** Returns a list of full paths that reference the supplied inode.
- **Notes:** Helpful in tracking copies or renames across the same filesystem.

### `blkls`
- **What it is:** List contents of unallocated blocks.
- **What it does / when:** Produce a stream of unallocated block data which can be piped into carving tools (reduces noise vs carving entire image).
- **Example:**
```bash
blkls -o 2048 image.dd > unallocated.blkls
scalpel -c scalpel.conf -o carved_out -O unallocated.blkls
```
- **Interpreting output:** `blkls` outputs raw block bytes; carved files are placed in carving output directory.
- **Notes:** Using `blkls` before carving reduces false positives and processing time.

### `fsstat`
- **What it is:** Print filesystem statistics and layout (TSK).
- **What it does / when:** Display superblock-like info: offset, block size, inode size, number of blocks, first inode, etc.
- **Example:**
```bash
fsstat -o 2048 image.dd
```
- **Interpreting output:** Shows File System Type, inode count, block size, first non-reserved inode, and allocation groups. Use to confirm parameters for other tools and calculate offsets.
- **Notes:** Very helpful to understand filesystem internals and guidance for carving and inode interpretation.

---
## 5. Low-level file extraction & inode inspection (extras)

### `icat` vs `dd if=... bs=... skip=...`
- **What it is:** `icat` extracts by inode; `dd` extracts by byte offset.
- **When to use which:** Use `icat` when you know the inode (Safer for recovering deleted files). Use `dd` when you know an exact offset/length (e.g., binwalk shows offset).
- **Example `dd` extraction (from binwalk offset):**
```bash
dd if=image.dd of=embedded.bin bs=1 skip=2389690
```
- **Interpreting output:** Produces a new binary starting at given offset; often used to extract embedded files reported by `binwalk`.
- **Notes:** `dd` with `bs=1` is slow-`bs=512` or larger with `skip=$((offset/512))` may be faster if offset is divisible by block size.

### `ifind` (TSK)
- **What it is:** Find inode number by meta address (less commonly used).
- **What it does / when:** Map a filesystem metadata address to its inode number; useful for low-level investigations.
- **Example:**
```bash
ifind -o 2048 image.dd 0x12345
```
- **Interpreting output:** Returns inode number associated to the provided metadata address.
- **Notes:** Advanced use; not required in typical lab workflows.

### `mmcat` / `mmv` (libewf / pyewf helpers)
- **What it is:** Extract file contents from EWF or memory images.
- **What it does / when:** `mmcat` can extract a file specified by offset from a mounted EWF; handy when working with E01 files.
- **Example:**
```bash
mmcat evidence.E01 12345 > recovered.dat
```
- **Notes:** Use when you need to extract raw bytes from EWF without converting whole image first.

---
## 6. Filesystem metadata & superblock tools

### `dumpe2fs`
- **What it is:** Show ext2/3/4 filesystem superblock and block group information.
- **What it does / when:** Display filesystem-level metadata, including creation time, block size, inode count, reserved blocks, and features.
- **Example:**
```bash
dumpe2fs -h /dev/loop0
```
- **Interpreting output:** Look for `Filesystem created`, `Block size`, `Filesystem state`, and `Mount count` - useful for assessing if FS was mounted and modified.
- **Notes:** Only for ext family. Requires read access to partition device or mounted loop device.

### `debugfs`
- **What it is:** Interactive ext filesystem debugger.
- **What it does / when:** Inspect/modify inodes, list directories, dump file contents, and examine free blocks. Extremely useful to inspect deleted inodes or block maps.
- **Example:**
```bash
debugfs -R "stat <512>" /dev/loop0
# or interactively
debugfs /dev/loop0
debugfs:  stat <512>
```
- **Interpreting output:** `stat` shows inode mode, UID/GID, size, block pointers, and timestamps. `ls` lists directories. `dump` writes file to local disk.
- **Notes:** `debugfs` can modify the filesystem-use read-only options or work on copies. Use `-w` carefully (write mode).

---
## 7. File carving & recovery tools

### `scalpel`
- **What it is:** Header/footer file carver (configurable signatures).
- **What it does / when:** Recover files based on signature patterns; good when filesystem metadata missing or corrupted.
- **Example:**
```bash
scalpel -c scalpel.conf -o scalpel_out image.dd
```
- **Interpreting output:** Recovered files in `scalpel_out/` and `scalpel.conf` audit file lists offsets and types. Filenames are generated; check `audit.txt` for original offsets.
- **Notes:** Configure `scalpel.conf` to tune signatures to your dataset; carving can produce many false positives.

### `foremost`
- **What it is:** Another signature-based carver.
- **What it does / when:** Quick carving with default signature set.
- **Example:**
```bash
foremost -i image.dd -o foremost_out
```
- **Interpreting output:** Carved files by type in separate folders; `audit.txt` shows offsets and results.
- **Notes:** Use alongside `scalpel` to maximize recovery.

### `photorec`
- **What it is:** Part of TestDisk suite, interactive carver for many file types.
- **What it does / when:** Interactive recovery by file type and region; useful if you prefer guided options.
- **Example:** `photorec image.dd` and follow prompts.
- **Interpreting output:** Outputs recovered files by extension into a directory; massive output so filter after recovery.
- **Notes:** Photorec is robust but can recover many unrelated files - filter with `file` and `hashdeep`.

---
## 8. Helpful low-level inspection tools

### `file`
- **What it is:** Identify file type from magic numbers.
- **What it does / when:** Quick check to see if file is PDF, PNG, ELF, etc.
- **Example:**
```bash
file suspicious.bin
```
- **Interpreting output:** Human-readable file type string (e.g., "PDF document", "PNG image data"). If it reports `data`, the file lacks recognizable headers.
- **Notes:** Very first thing to run on unknown files.

### `hexdump -C` / `xxd`
- **What it is:** Hexadecimal dump utilities.
- **What it does / when:** Visualize raw bytes to spot headers, strings, or anomalies.
- **Example:**
```bash
hexdump -C suspicious.bin | head
xxd suspicious.bin | head
```
- **Interpreting output:** Left column = offset, middle = hex bytes, right = ASCII interpretation. Look for magic numbers (`%PDF-`, `\xff\xd8\xff` etc.).
- **Notes:** Useful prior to running carving or to confirm file signatures.

### `strings`
- **What it is:** Extract readable ASCII/UTF-8 sequences from binary blobs.
- **What it does / when:** Find embedded human-readable text, such as URLs, passwords, or base64 payloads.
- **Example:**
```bash
strings -n 8 file.bin | less
```
- **Interpreting output:** Lines are sequences ≥ N chars. Find potential clues like `PDF`, `http://`, or `BEGIN RSA PRIVATE KEY`.
- **Notes:** False positives common; use as lead generator, then extract and verify.

### `grep`, `sed`, `awk`
- **What it is:** Text processing staples.
- **What it does / when:** Filter and extract relevant lines from extracted text or `fls` outputs.
- **Example:**
```bash
grep -i "password" -R extracted/
awk -F: '{print $1}' fls.txt | sort -u
```
- **Notes:** Mastering these will greatly speed up triage.

---
## 9. NTFS-specific quick tools

### `ntfsinfo` / `ntfsls` / `ntfscat` (ntfs-3g / ntfsprogs)
- **What it is:** Tools for examining NTFS filesystems and MFT records.
- **What it does / when:** Show volume information, list directories, and dump file contents from NTFS partitions.
- **Example:**
```bash
ntfsinfo -m /dev/loop1
ntfsls -m /dev/loop1 /Users/alice/Desktop
ntfscat -m /dev/loop1 -f 1024 > recovered_file
```
- **Interpreting output:** `ntfsinfo` lists MFT location, cluster size. `ntfsls` shows files and $MFT entries. `ntfscat` outputs file contents.
- **Notes:** MFT analysis is powerful for timelines and deleted file recovery; use TSK tools for cross-platform consistency.

---
## 10. Timeline & event tools

### `fls` -> `mactime`
- **What it is:** Create a MAC-times timeline from filesystem metadata.
- **What it does / when:** Convert `fls` output to a `bodyfile` and run `mactime` to create a CSV timeline.
- **Example:**
```bash
fls -m / -r -o 2048 image.dd > bodyfile
mactime -b bodyfile > timeline.csv
```
- **Interpreting output:** `timeline.csv` lists events with date/time, inode, filename, and MAC flags (M = modified, A = accessed, C = changed, B = created). Use to reconstruct chronology.
- **Notes:** MAC times can be manipulated-corroborate with file contents, DB timestamps, or external sources.

### `log2timeline` / `plaso`
- **What it is:** Advanced aggregator for timelines (many artifact types).
- **What it does / when:** Parse OS and application logs into a unified timeline with many parsers (Windows, Linux, browser histories, etc.).
- **Example:**
```bash
log2timeline.py plaso.dump image.dd
psort.py -o L2tcsv plaso.dump > timeline.csv
```
- **Interpreting output:** Rich event entries with source types, timestamps, and details. More informative than `mactime` but heavier to run.
- **Notes:** Use for deep investigations when many log sources are present.

---
## 11. Hashing & integrity

### `sha256sum`, `md5sum`, `hashdeep`
- **What it is:** Compute and verify cryptographic hashes.
- **What it does / when:** Verify integrity of images and extracted files; create hash lists for evidence bundles.
- **Example:**
```bash
sha256sum image.dd > image.sha256
hashdeep -r extracted/ -a -v > extracted_hashes.txt
```
- **Interpreting output:** Hash lines show `<hash>  <filename>`. `hashdeep` can identify duplicates and mismatches.
- **Notes:** Use SHA-256 for reporting; keep hash logs with chain-of-custody.

---
## 12. Quick workflow example (putting commands in order)

1. **Image & hash:** `dcfldd if=/dev/sdb of=image.dd hash=sha256 hashlog=image.sha256`  
2. **Partition discovery:** `mmls image.dd` -> determine offset.  
3. **Mount partition read-only:** `mount -o ro,loop,offset=$OFFSET image.dd /mnt/target`  
4. **TSK enumeration:** `fls -r -o $START image.dd > fls.txt`  
5. **Inspect suspicious inode:** `istat -o $START image.dd $INODE` -> `icat -o $START image.dd $INODE > suspicious.pdf`  
6. **Carve unallocated blocks:** `blkls -o $START image.dd > unalloc.blkls` -> `scalpel -c scalpel.conf -o carved -O unalloc.blkls`  
7. **Correlate timeline:** `fls -m / -r -o $START image.dd > bodyfile` -> `mactime -b bodyfile > timeline.csv`  
8. **Document & hash outputs:** `sha256sum suspicious.pdf >> outputs.sha256`

---
## 13. Final tips & common pitfalls

- **Always work on copies** - not the original evidence. Keep original hash untouched.  
- **Mount read-only** to avoid accidental modifications.  
- **Sector vs byte offsets:** TSK tools report sectors; `mount` expects byte offsets - multiply by sector size (usually 512).  
- **Deleted ≠ unrecoverable:** Deleted files may still be recoverable until overwritten.  
- **Timestamps may be unreliable:** Do not treat MAC times as absolute proof without corroboration.  
- **Document every step**: exact commands, versions, and output snippets. These are crucial for reproducibility and admissibility.

---
**End of Filesystem Forensics Command Reference**

