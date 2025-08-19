import os
import socket
import sys

bufferSize = 1024             # socket Buffer size
serverAddr = sys.argv[1]        # server IP address
serverPort = 20001              # server por
UDP_SPort = sys.argv[2]         # UDP server port
TCP_CPort = sys.argv[3]         # TCP server port

def existsFile(name):
    dir_list = os.listdir(".")
    return name in dir_list


def dirCommand():
    UDPClientSocket = socket.socket(family=socket.AF_INET, type=socket.SOCK_DGRAM)
    bytesToSend = "dir".encode()
    UDPClientSocket.sendto(bytesToSend, serverAddr)

    msgFromServer = UDPClientSocket.recvfrom(bufferSize)
    decoded = msgFromServer[0].decode()
    for x in decoded.split(":"):
        print(x)
    UDPClientSocket.close()


def getCommand(cmd):
    remoteFile = cmd[1]
    localFile = cmd[2]
    if len(cmd) != 3:
        print("Invalid number of arguments")
        return
    elif existsFile(localFile):
        print("A file with the indicated name already exists on client")
        return
    UDPClientSocket = socket.socket(family=socket.AF_INET, type=socket.SOCK_DGRAM)
    ##supostamente devia ser divido por espacos e nao /
    bytesToSend = str.encode("get" + "/" + str(TCP_CPort) +"/"+ remoteFile)

    UDPClientSocket.sendto(bytesToSend,serverAddr)

    msgFromServer = UDPClientSocket.recvfrom(bufferSize)
    decoded = msgFromServer[0].decode()

    UDPClientSocket.close()

    if decoded == "nack":
        print("The indicated file does not exist on the server")
        return
    else:
        clientTCPSocket = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)
        clientTCPSocket.connect((serverAddr,serverPort))

        with open(localFile, 'wb') as file:
            while True:
                sentenceRecv = clientTCPSocket.recv(bufferSize)

                if not sentenceRecv:
                    break

                file.write(sentenceRecv)

        clientTCPSocket.close()

def putCommand(cmd):
    localFile = cmd[1]
    remoteFile = cmd[2]
    if len(cmd) != 3:
        print("Invalid number of arguments")
        return
    elif not existsFile(localFile):
        print("The indicated file does not exist on the client")
        return
    UDPClientSocket = socket.socket(family=socket.AF_INET, type=socket.SOCK_DGRAM)
    ##supostamente devia ser divido por espacos e nao /
    bytesToSend = str.encode("put" + "/" + str(TCP_CPort) +"/"+ remoteFile)

    UDPClientSocket.sendto(bytesToSend,serverAddr)

    msgFromServer = UDPClientSocket.recvfrom(bufferSize)
    decoded = msgFromServer[0].decode()

    UDPClientSocket.close()

    if decoded == "nack":
        print("The indicated file with the indicated name already exist on the server")
        return
    else:
        clientTCPSocket = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)
        clientTCPSocket.connect((serverAddr,serverPort))

        with open(localFile, 'rb') as file:
            while True:
                bytesToSend = file.read(bufferSize)
                if not bytesToSend:
                    break
                clientTCPSocket.sendall(bytesToSend)

        clientTCPSocket.close()


def execCommand(cmd):
    if len(cmd) != 2:
        print("Invalid number of arguments")
        return
    elif not existsFile(cmd[1]):
        print("The indicated file does not exist on the client")
        return
    else:
        with open(cmd[1],'r') as file:
            while True:
                line = file.readline().split(" ")
                if not line:
                        break
                executeCommands(line)




def executeCommands(cmd):
    if cmd[0] == "dir":
        dirCommand()
    elif cmd[0] == "get":
        getCommand(cmd)
    elif cmd[0] == "put":
        putCommand(cmd)

def main():

    while True:
        cmd = input().strip().split(" ")
        if len(cmd) == 0:
            continue
        if cmd[0] == "quit":
            print("Exiting Client")
            break
        elif cmd[0] == "exec":
            execCommand(cmd)
        else:
             executeCommands(cmd)

main()
