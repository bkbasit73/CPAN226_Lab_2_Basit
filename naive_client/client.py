# This program was modified by Basit / n01381962  # IMPROVEMENT: required header for submission

import socket  # IMPROVEMENT: UDP networking
import argparse  # IMPROVEMENT: command-line arguments
import time  # IMPROVEMENT: pacing + timeout tuning
import os  # IMPROVEMENT: file existence check
import struct  # IMPROVEMENT: pack/unpack sequence numbers + ACKs


CHUNK_SIZE = 512  # IMPROVEMENT: smaller packets reduce relay/UDP buffer issues
ACK_SIZE = 4  # IMPROVEMENT: ACK is a 4-byte unsigned int
ACK_TIMEOUT_SEC = 3.0  # IMPROVEMENT: timeout for retransmission on loss


def run_client(target_ip, target_port, input_file):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # IMPROVEMENT: create UDP socket
    sock.settimeout(ACK_TIMEOUT_SEC)  # IMPROVEMENT: enable ACK waiting with timeout
    server_address = (target_ip, target_port)  # IMPROVEMENT: destination tuple for sendto()

    sequence_number = 0  # IMPROVEMENT: start sequence at 0 for ordering/reliability

    print(f"[*] Sending file '{input_file}' to {target_ip}:{target_port}")  # IMPROVEMENT: user feedback

    if not os.path.exists(input_file):  # IMPROVEMENT: validate input file exists
        print(f"[!] Error: File '{input_file}' not found.")  # IMPROVEMENT: clear error message
        return  # IMPROVEMENT: stop early if missing file

    try:
        with open(input_file, "rb") as f:  # IMPROVEMENT: open file in binary mode
            while True:
                chunk = f.read(CHUNK_SIZE)  # IMPROVEMENT: read next chunk
                if not chunk:  # IMPROVEMENT: EOF check
                    break  # IMPROVEMENT: exit loop at end of file

                header = struct.pack("!I", sequence_number)  # IMPROVEMENT: 4-byte seq header (network byte order)
                packet = header + chunk  # IMPROVEMENT: build packet [seq|data]

                while True:  # IMPROVEMENT: stop-and-wait resend loop
                    sock.sendto(packet, server_address)  # IMPROVEMENT: send current packet

                    try:
                        ack_packet, _ = sock.recvfrom(ACK_SIZE)  # IMPROVEMENT: wait for ACK
                        ack_num = struct.unpack("!I", ack_packet)[0]  # IMPROVEMENT: decode ACK seq

                        if ack_num == sequence_number:  # IMPROVEMENT: correct ACK received
                            sequence_number += 1  # IMPROVEMENT: advance only after correct ACK
                            break  # IMPROVEMENT: proceed to next chunk

                    except socket.timeout:  # IMPROVEMENT: handle loss (data or ACK)
                        print(f"[!] Timeout, resending seq={sequence_number}")  # IMPROVEMENT: show retransmit

                time.sleep(0.001)  # IMPROVEMENT: small delay to reduce local buffer pressure

        # Reliable EOF: empty payload with its own sequence number
        eof_header = struct.pack("!I", sequence_number)  # IMPROVEMENT: EOF header with final seq
        eof_packet = eof_header + b""  # IMPROVEMENT: empty payload indicates EOF

        while True:  # IMPROVEMENT: ensure EOF is acknowledged too
            sock.sendto(eof_packet, server_address)  # IMPROVEMENT: send EOF packet
            try:
                ack_packet, _ = sock.recvfrom(ACK_SIZE)  # IMPROVEMENT: wait for EOF ACK
                ack_num = struct.unpack("!I", ack_packet)[0]  # IMPROVEMENT: decode EOF ACK
                if ack_num == sequence_number:  # IMPROVEMENT: EOF ACK matches
                    break  # IMPROVEMENT: done
            except socket.timeout:  # IMPROVEMENT: retransmit EOF on loss
                print(f"[!] Timeout, resending EOF seq={sequence_number}")  # IMPROVEMENT: show EOF retry

        print("[*] File transmission complete.")  # IMPROVEMENT: completion message

    except Exception as e:
        print(f"[!] Error: {e}")  # IMPROVEMENT: show exception details

    finally:
        sock.close()  # IMPROVEMENT: close socket cleanly


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reliable UDP File Sender (Stop-and-Wait)")  # IMPROVEMENT: clearer description
    parser.add_argument("--target_ip", type=str, default="127.0.0.1", help="Destination IP (Relay or Server)")  # IMPROVEMENT: ip arg
    parser.add_argument("--target_port", type=int, default=12000, help="Destination Port")  # IMPROVEMENT: port arg
    parser.add_argument("--file", type=str, required=True, help="Path to file to send")  # IMPROVEMENT: file arg
    args = parser.parse_args()  # IMPROVEMENT: parse CLI args

    run_client(args.target_ip, args.target_port, args.file)  # IMPROVEMENT: run client
