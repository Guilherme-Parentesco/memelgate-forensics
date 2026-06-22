# Tutorial III - Section 3: Display Filter Examples - Answers

**Context:** the suspicious host referenced in the tutorial has MAC `08:00:27:12:c8:21` and IP `192.168.122.113`. Below are full answers to each question in Section 3 (subsections 3.1-3.7). The responses assume the packet-list screenshots illustrate common suspicious patterns described in the tutorial (ARP probing/spoofing, SSH sessions, RST floods, HTTP search paths, HTTP file contents containing "mail", and many incoming SYNs).

---

## 3.1 ARP Example

**Filters used:** `arp` AND `eth.src == 08:00:27:12:c8:21`

**1. Is the resulting list of packets normal, or do you find anything suspicious about it?**  
The list is suspicious if it shows an unusually large number of ARP replies or gratuitous ARP announcements coming from `08:00:27:12:c8:21`, especially if those ARP messages claim to be the gateway/router IP or many different IP addresses. Normal behavior would show occasional ARP requests and replies for address resolution (e.g., resolving gateway or a few local hosts). Suspicious indicators include:

- Repeated ARP replies (without corresponding requests).
- Gratuitous ARP packets (ARP replies that advertise an IP->MAC mapping proactively).
- **Many ARP requests targeting many different IP addresses in quick succession (ARP scanning).**

If the screenshot shows frequent gratuitous ARPs or ARP replies claiming the gateway's IP from this MAC, that indicates malicious ARP activity (ARP spoofing/poisoning). If it shows only occasional legitimate requests (e.g., for the local gateway or known peers), it's normal.

**2. What kinds of user actions may such a filter be used to identify?**  
This filter helps identify:

- **Host discovery or scanning (a host probing many IPs on the LAN).**
- ARP spoofing / ARP poisoning (a host claiming IPs that aren’t actually assigned to it).
- Misconfigured hosts that broadcast gratuitous ARP too frequently.
- Changes in topology (a legitimate device that recently changed its MAC/IP).

Use cases: identifying machines performing network discovery, machines attempting to impersonate the gateway (MITM), or devices causing ARP noise that could disrupt local networking.

---

## 3.2 Another ARP Example

**Filters used:** `arp` AND `eth.src == 08:00:27:12:c8:21`

**1. Is the resulting list of packets normal, or do you find anything suspicious about it?**  
This capture is likely **suspicious**. **If the packet list shows that the host `08:00:27:12:c8:21` is repeatedly sending ARP replies advertising that it is the owner of another host’s IP (most commonly the gateway), or it sends many replies for different IPs quickly, that points to ARP poisoning.**!! Normal clients do not repeatedly claim ownership of other IP addresses.

**2. Can you identify what type of attack may have been performed during this capture? If so, who performed it and what might be the objective of the attack?**  
- ************Type of attack:** ARP spoofing / ARP poisoning (a local network man-in-the-middle technique).  **********
- **Likely actor:** The host with MAC `08:00:27:12:c8:21` (the filter shows it as the source).  
- **Objective:** To poison the ARP caches of other hosts so that traffic intended for a target (e.g., the gateway) is redirected through the attacker’s machine - enabling passive eavesdropping, traffic manipulation, session hijacking, or selective dropping (DoS). Secondary goals could include harvesting credentials, injecting content, or redirecting users to phishing sites.

**How to confirm:**  
- Check ARP tables on victim machines (`arp -a` on Windows/Unix) and compare with capture timestamps.  
- Verify whether the gateway MAC in captures alternates between the real gateway and the attacker's MAC.  
- Look for corresponding changes in traffic flow (e.g., traffic to/from victims actually goes through the attacker’s IP/MAC).  
- Correlate with endpoint logs (system or security logs) and use host-based evidence to see ARP cache updates.

---

## 3.3 SSH Example

**Filters used:** `ssh`

**1. Is it usual to see SSH traffic in a capture? Could it have been generated automatically by a device?**  
Yes, it is common to see SSH traffic whenever a host uses SSH (remote shell sessions, SFTP, scp, automated backups, configuration management, orchestration tools like Ansible, automated cron jobs invoking scp/ssh, or container/orchestration systems). Devices and services often generate SSH sessions automatically (e.g., scheduled backups to a remote host, monitoring agents, or management consoles). So seeing SSH by itself is not necessarily malicious.

**2. Can you obtain any information just from this capture, even though it is encrypted?**  
Even though SSH payloads are encrypted, the capture can reveal meta-information:

- **Source and destination IPs and ports** - who connected to whom.  
- **Timestamps and session duration** - how long a session lasted, number of bytes transferred.  
- **SSH version strings** - the initial TCP handshake typically reveals the client and server identification strings (for example: `SSH-2.0-OpenSSH_8.2p1`), which can leak software versions.  
- **Session patterns** - repeated failed attempts or many short connections may indicate brute-force attempts or automation.  
- **Data transfer volumes** - large uploads/downloads may indicate file transfers.  
- **Public key fingerprint exchange is not visible** but the key exchange algorithms used may be inferred from protocol negotiation in clear-text packets (initial banners).

**3. Do you have any hypotheses related to what may have been done by the user? What method could you use to confirm your hypotheses?**  
- **Hypotheses:** The user may have: logged into a remote host for interactive work; transferred files via scp/sftp; or an automated job may have started an SSH session. If many short attempts are seen, it could be a brute-force attempt or an automated script. If large volumes of data are transferred after the SSH handshake, likely file transfer occurred.  
- **How to confirm:**  
  - Inspect host logs: `~/.ssh/` logs, `/var/log/auth.log`, Windows Event Logs for WinSCP/SSH clients, or `sshd` logs on the server side.  
  - Correlate timestamps between network capture and system logs.  
  - On the client, look for command history, scp/sftp process invocations, or scheduled jobs (cron/Task Scheduler).  
  - If the SSH server’s logs are available, check authentication records, session start/stop times, transferred files, and commands executed (if auditing is enabled).  
  - Use endpoint forensic techniques (process lists, shell history, artifact timelines).

---

## 3.4 TCP Reset Flag Example

**Filters used:** `tcp.flags.reset == 1` AND `ip.dst == 192.168.122.113`

**1. What do you think is the objective of such a filter? Explain in simple terms what you think the filter is looking for.**  
The filter finds TCP packets whose RST (reset) flag is set and are destined to `192.168.122.113`. In simple terms: it looks for attempts to abruptly terminate TCP connections involving the target host. Analysts use it to find connection resets that may indicate errors, misconfigured services, active connection termination attempts, or malicious activity (like RST injection to tear down sessions).

**2. Is the resulting packet list normal or do you find anything suspicious about it?**  
- **Normal explanation:** Occasional RSTs are normal (e.g., ********when a closed port gets a connection attempt********, or when an application aborts a connection).  
- **Suspicious indicators:** A high volume of RST packets from many different external IPs, or RSTs that occur immediately after connection establishment attempts, ******suggests scanning behavior****** or an attempt to disrupt communications. Additionally, RSTs with spoofed source IPs or unexpected sources may indicate RST injection (an attacker trying to tear down legitimate connections). If the reset packets are coming *from* the destination immediately after SYN/ACK replies, it could indicate the destination actively refusing or dropping connections (possible defensive firewalling or a misconfigured service).

If the screenshot shows many RSTs aimed at `192.168.122.113` in a short time frame, that is suspicious and could indicate either active scanning (hosts probing ports and triggering RST responses) or an active attempt to terminate sessions (DoS via RST, or RST injection).

---

## 3.5 HTTP Path Example

**Filters used:** `http2.headers.path contains "search"`

**1. What do you think is the objective of such a filter? Explain what you think the filter is looking for.**  
The filter searches HTTP/2 requests whose path contains the substring `"search"`. The objective is to find web requests to search endpoints (web search, site internal search features, API calls using “search” in URL path), likely to extract queries, user search terms, or calls to search APIs that may reveal user intent or sensitive queries.

**2. From what you can see in this list, can you give an example of a piece of information that you can learn?**  
From matching packets you can often learn:

- The exact **URL path** and query parameters (e.g., `/search?q=password+reset` in GET requests or search payloads in POSTs).  
- **Search terms** submitted by users (if they are in the URL or in unencrypted payloads).  
- The **service** being queried (e.g., Google, site-specific search endpoints).  
- The referring page and timing information - which can be correlated to identify what user was looking for.  
Example: seeing a path like `/search?q=bank+login` tells you the user performed a search containing “bank login”.

Note: For HTTP/2, path/header details may be visible if not encrypted end-to-end (but when using HTTPS, header values are encrypted; this filter would only work on unencrypted HTTP traffic or if TLS keys are available to decrypt).

---

## 3.6 HTTP File Data Example

**Filters used:** `http.file_data contains "mail"`

**1. What do you think is the objective of such a filter? Explain what you think the filter is looking for.**  
This filter looks inside HTTP-transferred file contents for the string `"mail"`. The objective is to detect HTTP payloads (files downloaded or uploaded over HTTP) that contain the substring “mail” - useful to find files related to email (mailboxes, `.eml` files, webmail HTML, or strings like “mail@domain.com”), or generic mail-related content that may contain addresses, headers (`From:`, `To:`), or credentials leaked in mail artifacts.

**2. How can you modify the filter to perform a more targeted search?**  
To increase precision:

- Search for email address patterns: `http.file_data matches "(?i)[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"` (a regular expression for email addresses; `(?i)` makes it case-insensitive).  
- Look for common mail headers: `http.file_data contains "From:"` or `http.file_data contains "Subject:"`.  
- Search for `mail@` specifically: `http.file_data contains "mail@"`.  
- Narrow by content type (if available): for example, restrict to HTTP objects whose `Content-Type` suggests mail or text (`http.content_type contains "message"` or similar).  
- Combine with host filter for target server: `http.host == "example.com" && http.file_data contains "mail"`.  
- Use lower/upper case independence or regex to cover variations: `http.file_data matches "(?i)\bmail\b"` to find the standalone word ‘mail’ case-insensitive.

---

## 3.7 TCP Syn Flag Example

**Filters used:**  
- `tcp.flags.syn == 1`  
- `tcp.flags.ack == 0`  
- `ip.dst == 192.168.122.113`

**1. Is the resulting list of packets normal, or do you find anything suspicious about it?**  
The list is suspicious if it contains **many** SYN packets from many different sources or many SYNs in rapid succession targeted at `192.168.122.113`. A small number of SYN packets (normal connection attempts) is normal. ******Many SYNs with no corresponding ACKs or no completed handshakes suggests scanning (SYN scan) or a SYN flood (a DoS technique)******. If the screenshot shows repeated SYNs to many different destination ports or many SYNs with spoofed source IPs, that is a strong indicator of malicious reconnaissance or DoS.

**2. What kind of packet does the combination `tcp.flags.syn == 1 && tcp.flags.ack == 0` filter for? Explain in simple terms.**  
This combination matches **TCP SYN** packets - the very first packet of the TCP three-way handshake used to initiate a TCP connection. In plain terms: this filter finds attempts to start new TCP connections (but not the responses that acknowledge them).

**3. Why would it be relevant to perform such a search with the user’s computer as destination?**  
Because it allows you to detect **incoming connection attempts or scans** aimed at the user's machine. ******This reveals reconnaissance (which ports are being probed), brute-force connection attempts, and potential DoS attacks (if there are many SYNs)******. ******Monitoring SYNs helps identify attackers attempting to find open services on the target, or attempts to overwhelm the host with half-open connections.******

---

## Final notes / investigation checklist (general steps to follow)

1. **Follow-up analysis:** for each suspicious finding, use `Follow TCP/HTTP/TLS Stream` to inspect the entire conversation (where possible).  
2. **Decryption:** if TLS is present and you have the relevant keys (e.g., via an SSL key log), configure Wireshark to decrypt TLS to inspect HTTP/2 headers and payloads.  
3. **Correlate:** cross-check network timestamps with endpoint logs (auth logs, system logs, application logs).  
4. **Identify origin:** examine source IP distribution, source MACs, timing patterns, and whether addresses are internal or external.  
5. **Contain & remediate:** isolate offending hosts (if malicious), clear poisoned ARP entries, update firewall rules, and collect endpoint artifacts for forensic analysis.

---

*Prepared by the assistant after analysing Section 3 images and the expected packet-list patterns shown in the tutorial PDF.*  
