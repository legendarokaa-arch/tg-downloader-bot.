import os
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
import subprocess
import time

# Запускаем твоего бота в фоне
def run_bot():
    subprocess.run(["python", "bot.py"])

# Простой сервер, чтобы Koyeb думал, что мы сайт
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running")

if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), Handler)
    print(f"Server listening on port {port}")
    server.serve_forever()

