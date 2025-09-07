from http_server import Serv
from http.server import ThreadingHTTPServer
from udp_server import UDPServer
import threading

HTTP_PORT = 80
HTTP_IP = "0.0.0.0"

UDP_PORT = 80
UDP_IP = "0.0.0.0"

udp_server = UDPServer(host=UDP_IP, port=UDP_PORT)
threading.Thread(target=udp_server.forever, daemon=True).start()

Serv.udp_server = udp_server

httpd = ThreadingHTTPServer((HTTP_IP, HTTP_PORT), Serv)

print(f"HTTP running in {HTTP_IP}:{HTTP_PORT}")
print(f"UDP running in {UDP_IP}:{UDP_PORT}")

httpd.serve_forever()