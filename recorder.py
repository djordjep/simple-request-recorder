import socket
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
from urllib.parse import urlparse


class ProxyRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self, body=True):
        self.handle_request('GET')

    def do_POST(self):
        self.handle_request('POST')

    def do_PUT(self):
        self.handle_request('PUT')

    def do_DELETE(self):
        self.handle_request('DELETE')

    def do_HEAD(self):
        self.handle_request('HEAD')

    def do_OPTIONS(self):
        self.handle_request('OPTIONS')

    def handle_request(self, method):
        req_header = self.headers
        parsed_path = urlparse(self.path)
        dest_host = parsed_path.hostname
        dest_port = parsed_path.port or (443 if parsed_path.scheme == 'https' else 80)
        
        should_record = (self.server.target_host is None or dest_host.lower() == self.server.target_host.lower())
        
        content_length = int(req_header.get('Content-Length', 0))
        req_body = self.rfile.read(content_length) if content_length > 0 else None

        if should_record:
            # Reconstruct and print the raw request
            request_line = f"{method} {self.path} {self.protocol_version}\r\n"
            headers = str(req_header)
            raw_request = request_line.encode('utf-8') + headers.encode('utf-8')
            if req_body:
                raw_request += b'\r\n' + req_body
            
            print("--- Request ---")
            try:
                print(raw_request.decode('utf-8', errors='ignore'))
            except Exception as e:
                print(f"Error decoding request for printing: {e}")
            print("-----------------")

        try:
            with socket.create_connection((dest_host, dest_port)) as sock:
                # Reconstruct request for forwarding.
                # BaseHTTPRequestHandler modifies path for proxy requests, need to use original
                path_for_forwarding = parsed_path.path
                if parsed_path.query:
                    path_for_forwarding += '?' + parsed_path.query
                
                request_line_fwd = f"{method} {path_for_forwarding} {self.protocol_version}\r\n"
                sock.sendall(request_line_fwd.encode('utf-8'))

                for key, value in req_header.items():
                    header_line = f"{key}: {value}\r\n"
                    sock.sendall(header_line.encode('utf-8'))
                sock.sendall(b'\r\n')

                if req_body:
                    sock.sendall(req_body)

                # Receive and process response
                response_data = b''
                while True:
                    chunk = sock.recv(8192)
                    if not chunk:
                        break
                    response_data += chunk
                
                # Split headers from body
                parts = response_data.split(b'\r\n\r\n', 1)
                response_headers_raw = parts[0]
                response_body = parts[1] if len(parts) > 1 else b''

                # Parse status line and headers
                status_line = response_headers_raw.split(b'\r\n')[0]
                self.protocol_version, status_code, status_message = status_line.decode('utf-8').split(' ', 2)

                self.send_response(int(status_code), status_message)

                response_headers = response_headers_raw.split(b'\r\n')[1:]
                for header in response_headers:
                    key, value = header.decode('utf-8').split(': ', 1)
                    # Exclude transfer-encoding as we are sending the whole body at once
                    if key.lower() != 'transfer-encoding':
                        self.send_header(key, value)
                self.end_headers()
                
                self.wfile.write(response_body)

                if should_record:
                    print("--- Response ---")
                    try:
                        print(response_data.decode('utf-8', errors='ignore'))
                    except Exception as e:
                        print(f"Error decoding response for printing: {e}")
                    print("------------------")

        except Exception as e:
            self.send_error(500, f'Error forwarding request: {e}')
            print(f"Error forwarding request to {dest_host}:{dest_port}: {e}")

class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    def __init__(self, server_address, RequestHandlerClass, target_host=None):
        super().__init__(server_address, RequestHandlerClass)
        self.target_host = target_host


def main():
    if len(sys.argv) < 2:
        target_host = None
        print("Recording all HTTP requests. To filter, provide a hostname as an argument.")
    else:
        target_host = sys.argv[1]
        print(f"Recording requests for host: {target_host}")

    proxy_port = 8080
    server_address = ('', proxy_port)
    
    httpd = ThreadingHTTPServer(server_address, ProxyRequestHandler, target_host)
    
    print(f"Proxy server listening on port {proxy_port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down proxy server.")
        httpd.shutdown()
        httpd.server_close()

if __name__ == '__main__':
    main()
