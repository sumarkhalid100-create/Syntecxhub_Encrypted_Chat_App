
import socket
import threading
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import os

# --- ENCRYPTION SETUP ---
# In a real app, this key would be securely exchanged. 
# For this project, we are using a Pre-Shared Key (PSK). It MUST be 16, 24, or 32 bytes long.
SECRET_KEY = b'ThisIsA16ByteKey' 

def encrypt_message(message):
    """Encrypts a string message using AES-CBC and a random IV."""
    iv = os.urandom(16) # Generate a new random IV for every message
    cipher = AES.new(SECRET_KEY, AES.MODE_CBC, iv)
    # Pad the message so its length is a multiple of the block size
    padded_message = pad(message.encode('utf-8'), AES.block_size)
    ciphertext = cipher.encrypt(padded_message)
    # Prepend the IV to the ciphertext so the receiver can use it to decrypt
    return iv + ciphertext

def decrypt_message(encrypted_data):
    """Decrypts data by extracting the IV and using the AES key."""
    iv = encrypted_data[:16] # Extract the first 16 bytes (the IV)
    ciphertext = encrypted_data[16:] # The rest is the actual encrypted message
    cipher = AES.new(SECRET_KEY, AES.MODE_CBC, iv)
    # Decrypt and unpad to get the original string back
    decrypted_message = unpad(cipher.decrypt(ciphertext), AES.block_size)
    return decrypted_message.decode('utf-8')

# --- NETWORKING SETUP ---
username = input("Choose your username: ")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(('127.0.0.1', 55555))

def receive_messages():
    """Listens for incoming messages from the server and decrypts them."""
    while True:
        try:
            message = client.recv(1024)
            if message == b"USERNAME":
                client.send(username.encode('utf-8'))
            else:
                # If it's a normal message, decrypt it
                decrypted = decrypt_message(message)
                print(f"\n{decrypted}")
        except Exception as e:
            print("An error occurred or connection lost.")
            client.close()
            break

def write_messages():
    """Takes user input, encrypts it, and sends it to the server."""
    while True:
        user_input = input("")
        full_message = f"{username}: {user_input}"
        encrypted_data = encrypt_message(full_message)
        client.send(encrypted_data)

# Run the receiving and writing loops simultaneously using threads
receive_thread = threading.Thread(target=receive_messages)
receive_thread.start()

write_thread = threading.Thread(target=write_messages)
write_thread.start()