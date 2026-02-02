# CPAN226 – Lab 2: Reliable UDP File Transfer

**Student Name:** Abdul Basit  
**Student ID:** n01381962  



## Overview

This lab demonstrates a reliable file transfer mechanism built on top of UDP.  
Because UDP does not guarantee packet delivery, ordering, or duplication prevention,
 additional logic was implemented to ensure successful file transfer even in poor network conditions.

The system consists of:
- A UDP client
- A UDP server
- A relay proxy that simulates packet loss and reordering

---

## Screenshot 1 – Direct Transfer (No Relay)

This screenshot shows:
- `old_lady.jpg` (original file)
- `received_direct.jpg` (received by the server)

The transfer was done **directly from client to server without the relay**, and the files match exactly.


## Screenshot 2 – Corrupted Transfer Through Relay (Test B)

This screenshot shows:
- `received_relay.jpg`

The relay was run with packet loss and packet reordering enabled.  
Because UDP is unreliable and no buffering logic was applied, the received image is corrupted.


## Screenshot 3 – Fixed Transfer Through Relay

This screenshot shows:
- `s3_fixed.jpg`

After implementing buffering, sequence numbers, acknowledgements (ACKs), and retransmission logic, the file is transferred correctly even with packet loss and reordering enabled.


## Screenshot 4 – Final Check (Ultimate Test)

This screenshot shows:
- `final_check.jpg`

The relay was run with:
```bash
python relay.py --loss 0.3 --reorder 0.2
