import paramiko
import socket

host = "192.168.56.2"
port = 22
user = "test"
pwd = "Abc@123456"

sock = socket.socket()
sock.connect((host, port))
t = paramiko.Transport(sock)
sec = t.get_security_options()

# 老版本属性名：kex、key_types
sec.kex = (
    "diffie-hellman-group14-sha1",
    "diffie-hellman-group-exchange-sha256",
    *sec.kex
)
sec.key_types = (
    "ssh-rsa",
    "rsa-sha2-256",
    "rsa-sha2-512",
    *sec.key_types
)

t.connect(username=user, password=pwd)
chan = t.open_session()
chan.exec_command("display version")
out = chan.recv(4096)
print(out.decode())
t.close()
