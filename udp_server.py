import socket
import hashlib
import os
import time

class Transfer:
    TIMEOUT_SECONDS = 10
    def __init__(self, transfer_id, size_b, md5, filename, client_ip=None):
        self.transfer_id = transfer_id
        self.size_b = size_b
        self.md5 = md5
        self.received_bytes = 0
        self.status = "pending"
        self.client_ip = client_ip
        self.filename = self.generate_filename(filename)
        self.filename_tmp = f"{self.filename}.tmp"
        self.last_received_time = time.time()

    def generate_filename(self, filename : str, folder='/home/user/nic/files/') -> str:
        base, ext = os.path.splitext(filename)
        count = 0
        new_file = os.path.join(folder, filename)
        while os.path.exists(new_file):
            new_file = os.path.join(folder, f"{base}_{count}{ext}")
            count += 1
        return new_file

    def append_chunk(self, data : bytes):
        with open(f"{self.filename_tmp}", 'ab') as f:
            f.write(data)
        self.received_bytes += len(data)
        self.last_received_time = time.time()

        if self.received_bytes >= self.size_b:
            self.finalize_file()

    def finalize_file(self):
        with open(self.filename_tmp, "rb") as f:
            file_md5 = hashlib.md5(f.read()).hexdigest()
        
        if file_md5 == self.md5:
            os.rename(self.filename_tmp, self.filename)
            self.status = "received"
        else:
            os.remove(self.filename_tmp)
            self.status = "error"

    def check_timeout(self):
        if self.status == "pending" and (time.time() - self.last_received_time) > self.TIMEOUT_SECONDS:
            self.status = "error"

class UDPServer:
    def __init__(self, host="0.0.0.0", port=80):
        self.host = host
        self.port = port
        self.transfers : dict[str, Transfer] = {}
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind((self.host, self.port))
    
    def add_transfer(self, transfer_id, size_b, md5, filename, client_ip=None):
        self.transfers[transfer_id] = Transfer(transfer_id, size_b, md5, filename, client_ip)

    def handle_packet(self, data : bytes, address):
        try:
            transfer_id_len = data[0]
            transfer_id = data[1:1+transfer_id_len].decode()
            payload = data[1+transfer_id_len:]

            print(transfer_id)
            if transfer_id not in self.transfers:
                print(f"UDP : TransferID {transfer_id} not found")
                return
            
            transfer = self.transfers[transfer_id]
            transfer.append_chunk(payload)

            print(f"UDP : Received {transfer.received_bytes} in {transfer_id} --- STATUS = {transfer.status}")
        
        except Exception as e:
            print(f"UDP : Error in {address} {e}")
    
    def forever(self):
        while True:
            data, address = self.sock.recvfrom(65535)
            self.handle_packet(data, address)