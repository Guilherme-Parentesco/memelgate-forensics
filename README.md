# MEMELgate - Forensics Cybersecurity Investigation

<p align="center">
  <img src="https://img.shields.io/badge/Grade-20%2F20-brightgreen?style=flat-square" alt="Grade: 20/20"/>
  <img src="https://img.shields.io/badge/Course-Forensics%20Cybersecurity-blue?style=flat-square" alt="Course"/>
  <img src="https://img.shields.io/badge/Institution-IST%20Lisboa-red?style=flat-square" alt="IST"/>
</p>

This repository contains the complete three-stage investigation for the "MEMELgate" case, a project for the Forensics Cybersecurity course at Instituto Superior Técnico (IST).

This investigation follows a realistic forensic scenario, beginning with the discovery of a suspicious flyer and culminating in the exposure of a complex corporate fraud and data exfiltration scheme. Each stage builds upon the last, employing a different set of forensic methodologies.

---

## The MEMELgate Investigation Overview

The project was divided into three progressive stages, each with its own set of objectives and evidence (CTF style).

### Stage I: The Flyer (File Forensics & Steganalysis)

* **Guidelines:** [Guidelines Document (PDF)](stage1/docs/csf2526-lab1.pdf)
* **Forensic Report:** [Stage I Report (PDF)](stage1/docs/csf2526-lab1-report.pdf)
* **Timeline:** [Stage I Timeline (PDF)](stage1/docs/csf2526-lab1-timeline.pdf)
* **Scenario:** The investigation began with suspicious "ZYRA" e-bike rental flyers found posted across the IST campus. Students reported that the flyer's QR code led to a fraudulent website.
* **Key finding:** Hidden data was extracted from the flyer using **steganalysis techniques**, revealing the first links in the chain of actors.

### Stage II: The Suspect (Volume & File System Forensics)

* **Guidelines:** [Guidelines Document (PDF)](stage2/docs/csf2526-lab2.pdf)
* **Forensic Report:** [Stage II Report (PDF)](stage2/docs/csf2526-lab2-report.pdf)
* **Timeline:** [Stage II Timeline (PDF)](stage2/docs/csf2526-lab2-timeline.pdf)
* **Scenario:** The investigation escalated to the primary suspect, a student linked to a phishing site's repository. Forensic images of his workstation and backup server were seized and provided for analysis.
* **Key finding:** File system forensics on the seized images uncovered deleted artefacts and communication logs that confirmed the suspect's involvement and pointed to the corporate network.

### Stage III: The Corporation (Network Forensics)

* **Guidelines:** [Guidelines Document (PDF)](stage3/docs/csf2526-lab3.pdf)
* **Forensic Report:** [Stage III Report (PDF)](stage3/docs/csf2526-lab3-report.pdf)
* **Timeline:** [Stage III Timeline (PDF)](stage3/docs/csf2526-lab3-timeline.pdf)
* **Scenario:** The investigation pivoted to MEMEL's internal network to find the original source of the leak and authenticate the documents.
* **Key finding:** Network traffic analysis and SSL/TLS decryption exposed the full data exfiltration path, proving the corporate fraud and identifying all actors involved.

---

## 🛠️ Tools & Techniques Employed

Throughout the three stages of this investigation, we utilized a wide range of forensic tools and methodologies, including but not limited to:

* **File Forensics:** `binwalk`, `dd`, `exiftool`, `zsteg`, `strings`, `hexedit`.
* **Steganalysis:** Least Significant Bit (LSB) analysis, audio (`.wav`) data hiding, image metadata embedding, and Base64 encoding within ELF binaries.
* **File System Forensics:** **The Sleuth Kit (TSK)** (including `mmls`, `fsstat`, `fls`, `icat`, `istat`, `blkls`, `fcat`, `ffind`, `ils`, and more), and file carving with `scalpel` and `foremost`.
* **Network Forensics:** **Wireshark** for packet analysis, TCP stream reconstruction, HTTP object extraction, and SSL/TLS decryption.
* **Log Analysis:** Correlation of `.bash_history`, `syslog`, `system.journal`, `irssi` chat logs, and other system logs.
* **Password Cracking:** `zip2john` and `john` (John the Ripper) for cracking password-protected archives.

---

## Our Team

| <div align="center"><a href="https://github.com/tomasf18"><img src="https://avatars.githubusercontent.com/u/122024767?v=4" width="150px;" alt="Tomás Santos"/></a><br/><strong>Tomás Santos</strong><br/>116122</div> | <div align="center"><a href="https://github.com/andrepires2211"><img src="https://avatars.githubusercontent.com/u/163666619?v=4" width="150px;" alt="André Pires"/></a><br/><strong>André Pires</strong><br/>116452</div> | <div align="center"><a href="https://github.com/Guilherme-Parentesco"><img src="https://avatars.githubusercontent.com/u/70451068?v=4" width="150px;" alt="Guilherme Pais"/></a><br/><strong>Guilherme Pais</strong><br/>116496</div> |
| --- | --- | --- |