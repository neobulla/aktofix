import http.server
import ssl
import os
import re
import urllib.request
import json

PORT = 443
HOST = '127.0.0.1'
CERT_FILE = 'server.crt'
KEY_FILE = 'server.key'
MODIFIED_JS_PATH = 'main.js'

def get_latest_version():
    try:
        url = "https://api.github.com/repos/akto-api-security/akto/releases/latest"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            tag = data.get("tag_name", "v1.92.11")
            return tag.lstrip('v')
    except Exception as e:
        print(f"Warning: Could not fetch latest version from GitHub: {e}")
        return "1.92.11"

LATEST_VERSION = get_latest_version()

class PatchHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        # Match /polaris_web/<version>/dist/main.js
        match = re.match(r'^/polaris_web/([^/]+)/dist/main\.js$', self.path)
        if match:
            version = match.group(1)
            print(f"Intercepted request for version: {version}")
            if os.path.exists(MODIFIED_JS_PATH):
                self.send_response(200)
                self.send_header('Content-Type', 'application/javascript')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                with open(MODIFIED_JS_PATH, 'rb') as f:
                    self.wfile.write(f.read())
            else:
                self.send_error(404, "Modified JS file not found")
        else:
            self.send_error(404, "Not Found")

def run():
    if not os.path.exists(CERT_FILE) or not os.path.exists(KEY_FILE):
        print(f"Error: {CERT_FILE} or {KEY_FILE} not found. Please run generate_cert.sh first.")
        return

    server_address = (HOST, PORT)
    httpd = http.server.HTTPServer(server_address, PatchHandler)
    
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile=CERT_FILE, keyfile=KEY_FILE)
    
    httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
    
    print(f"Server running at https://d1hvi6xs55woen.cloudfront.net")
    print(f"Latest Akto version detected: {LATEST_VERSION}")
    print(f"Serving modified JS for ANY version. Example path:")
    print(f"  https://d1hvi6xs55woen.cloudfront.net/polaris_web/{LATEST_VERSION}/dist/main.js")
    print("Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server.")
        httpd.server_close()

if __name__ == '__main__':
    run()
