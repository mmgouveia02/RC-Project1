import socket
import sys
import os

serverAddr = sys.argv[1]        # Server IP address
UDP_SPort = int(sys.argv[2])    # UDP server port
TCP_SPort = UDP_SPort + 1       # TCP port for file transfers
socketBuffer = 1024             # Buffer size for sockets

def existsFile(filename):
    return os.path.isfile(filename)

def getDirFiles():
    return os.listdir('.')

def dirCmd(UDPServerSocket, clientAddress):
    files = getDirFiles()
    if files:
        response = f"{len(files)}:" + ":".join(files)
    else:
        response = "nack 1"  
    UDPServerSocket.sendto(response.encode(), clientAddress)

def getCmd(UDPServerSocket, clientAddress, clientTCPPort, filename):
    if not existsFile(filename):
        nack_msg = "nack 2"  
        UDPServerSocket.sendto(nack_msg.encode(), clientAddress)
        return

    ack_msg = "ack"
    UDPServerSocket.sendto(ack_msg.encode(), clientAddress)

    serverTCPSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    serverTCPSocket.bind((serverAddr, TCP_SPort))
    serverTCPSocket.listen(1)

    conn, addr = serverTCPSocket.accept()

    with open(filename, 'rb') as file:
        while True:
            data = file.read(socketBuffer)
            if not data:
                break
            conn.sendall(data)

    conn.close()
    serverTCPSocket.close()

def putCmd(UDPServerSocket, clientAddress, clientTCPPort, filename):
    if existsFile(filename):
        nack_msg = "nack 3" 
        UDPServerSocket.sendto(nack_msg.encode(), clientAddress)
        return

    ack_msg = "ack"
    UDPServerSocket.sendto(ack_msg.encode(), clientAddress)

    serverTCPSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    serverTCPSocket.bind((serverAddr, TCP_SPort))
    serverTCPSocket.listen(1)

    conn, addr = serverTCPSocket.accept()

    with open(filename, 'wb') as file:
        while True:
            data = conn.recv(socketBuffer)
            if not data:
                break
            file.write(data)

    conn.close()
    serverTCPSocket.close()
    

def Server():
    UDPServerSocket = socket.socket(family=socket.AF_INET, type=socket.SOCK_DGRAM)
    UDPServerSocket.bind((serverAddr, UDP_SPort))

    print(f"UDP server up and listening on {serverAddr}:{UDP_SPort}")

    while True:
        bytesAddressPair = UDPServerSocket.recvfrom(socketBuffer)
        message = bytesAddressPair[0].decode()
        clientAddress = bytesAddressPair[1]

        print(f"Message from Client: {message}")
        print(f"Client IP Address: {clientAddress}")

        command_parts = message.split("/")
        if len(command_parts) == 0:
            continue

        command = command_parts[0]

        if command == "dir":
            dirCmd(UDPServerSocket, clientAddress)

        elif command == "get" and len(command_parts) == 3:
            clientTCPPort = int(command_parts[1])
            filename = command_parts[2]
            getCmd(UDPServerSocket, clientAddress, clientTCPPort, filename)

        elif command == "put" and len(command_parts) == 3:
            clientTCPPort = int(command_parts[1])
            filename = command_parts[2]
            putCmd(UDPServerSocket, clientAddress, clientTCPPort, filename)

        else:
            nack_msg = "nack"
            UDPServerSocket.sendto(nack_msg.encode(), clientAddress)

if __name__ == "__main__":
    Server()
