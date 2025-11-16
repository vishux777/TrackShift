import socket
import struct
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import lz4.frame

UDP_IP = "127.0.0.1"
UDP_PORT = 3000
ACK_IP = "127.0.0.1"
ACK_PORT = 3001

AES_KEY = bytes.fromhex(
    "00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff"
)
aesgcm = AESGCM(AES_KEY)

recv_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
recv_sock.bind((UDP_IP, UDP_PORT))

ack_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

print("\n===== RECEIVER STARTED (AES-GCM + LZ4) =====\n")

while True:
    packet, addr = recv_sock.recvfrom(65535)

    print("--------------------------------------------------")
    print(f"[PACKET ARRIVED] from {addr[0]}:{addr[1]}")
    print(f"Total bytes: {len(packet)}")

    seq, ptype = struct.unpack("!IB", packet[:5])
    print(f"Seq:  {seq}")
    print(f"Type: {ptype}")

    nonce = packet[5:17]
    ciphertext = packet[17:]

    print(f"Nonce ({len(nonce)} bytes): {nonce.hex()}")
    print(f"Ciphertext ({len(ciphertext)} bytes) received")

    try:
        compressed = aesgcm.decrypt(nonce, ciphertext, None)
        print(f"Decryption OK ({len(compressed)} bytes compressed)")

        plaintext = lz4.frame.decompress(compressed)
        data_text = plaintext.decode(errors="replace")

        print(f"Decompressed OK ({len(plaintext)} bytes)")
        print(f"DATA: {data_text}")

    except Exception as e:
        print(f"❌ ERROR decrypt/decompress seq={seq}: {e}")
        print("Skipping this packet.\n")
        continue

    ack = struct.pack("!IB", seq, 1)
    ack_sock.sendto(ack, (ACK_IP, ACK_PORT))
    print(f"ACK SENT → seq={seq}")
    print("--------------------------------------------------\n")
