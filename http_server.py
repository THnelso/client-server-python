from http.server import BaseHTTPRequestHandler
import json
import uuid
import socket
import time

class Serv(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/stats":
            fileCount = sum(1 for t in self.udp_server.transfers.values() if t.status == "received")
            clientCount = len({t.client_ip for t in self.udp_server.transfers.values()})
            stats = {"fileCount": fileCount, "clientCount": clientCount}

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(stats).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):

        def send_file_udp(file, transfer_id, udp_ip="0.0.0.0", udp_port=80, max_mbps=0.01):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                byter_per_sec = max_mbps * 1024 * 1024 // 8
                chunk_size = 1024
                delay = chunk_size / byter_per_sec
                with open(file, "rb") as f:
                    while chunk := f.read(chunk_size):
                        data = bytes([len(transfer_id)]) + transfer_id.encode() + chunk
                        sock.sendto(data, (udp_ip, udp_port))
                        time.sleep(delay)

            except Exception as e:
                raise RuntimeError(f"Error while sending file via UDP : {e}")

        if self.path == '/transfer':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data_bytes = self.rfile.read(content_length)
                post_data_dict = json.loads(post_data_bytes.decode('UTF-8'))
                file, sizeBytes, md5 = post_data_dict.values()
                transfer_id = str(uuid.uuid4())
                client_ip = self.client_address[0]
                
                self.udp_server.add_transfer(transfer_id, sizeBytes, md5, file, client_ip)
                send_file_udp(file, transfer_id, self.udp_server.host, self.udp_server.port)

                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(transfer_id.encode('utf-8'))
                
            except:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Invalid Request")
        else:
            self.send_response(404)
            self.end_headers()

        
    def do_PATCH(self):
        if self.path.startswith('/transfer/'):
            transfer_id = self.path.split('/')[-1]
            transfer = self.udp_server.transfers.get(transfer_id)
            
            if transfer:
                transfer.check_timeout()

            if not transfer:
                self.send_response(404)
            elif transfer.status == "received":
                self.send_response(204)
            elif transfer.status == "error":
                self.send_response(400)
            else:
                self.send_response(202)
            self.end_headers()

