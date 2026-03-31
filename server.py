
import socket
import threading
import logging

# Set up logging to save chat history and connections to a file
logging.basicConfig(filename='chat_server.log', level=logging.INFO, 
                    format='%(asctime)s - %(message)s')

# Server configuration
HOST = '127.0.0.1' # Localhost
PORT = 55555

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

clients = []
usernames = []

def broadcast(message, sender_client):
    """Sends the encrypted message to all clients except the sender."""
    for client in clients:
        if client != sender_client:
            try:
                client.send(message)
            except:
                # Remove disconnected clients
                index = clients.index(client)
                clients.remove(client)
                client.close()

def handle_client(client):
    """Listens for messages from a specific client."""
    while True:
        try:
            # Receive the encrypted message
            message = client.recv(1024)
            if message:
                logging.info(f"Encrypted message received and broadcasted: {message.hex()}")
                broadcast(message, client)
            else:
                break
        except:
            break
            
    # Cleanup on disconnect
    index = clients.index(client)
    clients.remove(client)
    client.close()
    username = usernames[index]
    usernames.remove(username)
    logging.info(f"{username} disconnected.")
    print(f"{username} disconnected.")

def receive_connections():
    """Main loop to accept new client connections."""
    print(f"Server is running and listening on {HOST}:{PORT}...")
    logging.info("Server started.")
    
    while True:
        client, address = server.accept()
        print(f"Connected with {str(address)}")
        logging.info(f"New connection from {str(address)}")

        # Ask client for a username (Not encrypted for simplicity of setup)
        client.send("USERNAME".encode('utf-8'))
        username = client.recv(1024).decode('utf-8')
        
        usernames.append(username)
        clients.append(client)
        
        print(f"Username of the client is {username}!")
        
        # Start a new thread to handle this specific client
        thread = threading.Thread(target=handle_client, args=(client,))
        thread.start()

if __name__ == "__main__":
    receive_connections()