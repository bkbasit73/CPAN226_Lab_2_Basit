# This program was modified by Basit / n01381962  # IMPROVEMENT: required header for submission

import socket  # IMPROVEMENT: UDP networking
import argparse  # IMPROVEMENT: command-line arguments
import struct  # IMPROVEMENT: unpack sequence numbers + pack ACKs


HEADER_SIZE = 4  # IMPROVEMENT: sequence header is 4 bytes (uint32)
RECV_BUF = 2048  # IMPROVEMENT: receive buffer must fit header + CHUNK_SIZE (512) safely


def run_server(port, output_file):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # IMPROVEMENT: create UDP socket
    server_address = ("", port)  # IMPROVEMENT: listen on all interfaces
    sock.bind(server_address)  # IMPROVEMENT: bind to port

    print(f"[*] Server listening on port {port}")  # IMPROVEMENT: status message

    expected_seq = 0  # IMPROVEMENT: next sequence number expected for in-order write
    buffer = {}  # IMPROVEMENT: store out-of-order packets {seq: data}

    with open(output_file, "wb") as f:  # IMPROVEMENT: open output file in binary write mode
        while True:  # IMPROVEMENT: receive packets until EOF
            packet, addr = sock.recvfrom(RECV_BUF)  # IMPROVEMENT: receive UDP datagram

            if len(packet) < HEADER_SIZE:  # IMPROVEMENT: ignore malformed packets
                continue  # IMPROVEMENT: skip bad packet

            seq = struct.unpack("!I", packet[:HEADER_SIZE])[0]  # IMPROVEMENT: decode sequence number
            data = packet[HEADER_SIZE:]  # IMPROVEMENT: extract payload after header

            ack = struct.pack("!I", seq)  # IMPROVEMENT: ACK echoes received sequence number
            sock.sendto(ack, addr)  # IMPROVEMENT: send ACK immediately (even if duplicate)

            if seq < expected_seq:  # IMPROVEMENT: duplicate/old packet already written
                continue  # IMPROVEMENT: ignore duplicates

            if seq == expected_seq:  # IMPROVEMENT: this is the next packet we need
                if len(data) == 0:  # IMPROVEMENT: empty payload means EOF
                    break  # IMPROVEMENT: stop receiving and finish file
                f.write(data)  # IMPROVEMENT: write in-order data
                expected_seq += 1  # IMPROVEMENT: advance expected sequence number

                while expected_seq in buffer:  # IMPROVEMENT: flush buffered packets in order
                    buffered_data = buffer.pop(expected_seq)  # IMPROVEMENT: remove from buffer
                    if len(buffered_data) == 0:  # IMPROVEMENT: buffered EOF reached
                        expected_seq += 1  # IMPROVEMENT: advance past EOF seq
                        sock.close()  # IMPROVEMENT: close socket before exiting
                        return  # IMPROVEMENT: exit server cleanly
                    f.write(buffered_data)  # IMPROVEMENT: write buffered in-order data
                    expected_seq += 1  # IMPROVEMENT: advance expected sequence number

            else:  # IMPROVEMENT: seq > expected, arrived out of order
                if seq not in buffer:  # IMPROVEMENT: avoid overwriting buffered data
                    buffer[seq] = data  # IMPROVEMENT: store for later

    sock.close()  # IMPROVEMENT: close socket after EOF
    print(f"[*] Saved file to {output_file}")  # IMPROVEMENT: completion message


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reliable UDP File Receiver (Stop-and-Wait + Reordering)")  # IMPROVEMENT: CLI description
    parser.add_argument("--port", type=int, default=12001, help="Port to listen on")  # IMPROVEMENT: port arg
    parser.add_argument("--output", type=str, required=True, help="Output filename")  # IMPROVEMENT: output arg
    args = parser.parse_args()  # IMPROVEMENT: parse CLI args

    run_server(args.port, args.output)  # IMPROVEMENT: run server
