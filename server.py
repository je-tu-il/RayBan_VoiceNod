"""
RayBan VoiceNod - Backend Server
Port: 8088
"""
import os, sys, json, http.server, socketserver, urllib.parse, urllib.request

PORT = 8088
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


STATE = {
    "is_recording": False,
    "last_transcript": "Coucou, je suis sur la route je serai la dans 10 minutes !",
    "whatsapp_recipient": "Groupe Amis",
    "last_sent_time": "18:42",
    "nod_count": 0
}

def handle_get(handler, parsed):
    if parsed.path == "/api/status":
        handler.send_response(200)
        handler.send_header("Content-Type", "application/json")
        handler.end_headers()
        handler.wfile.write(json.dumps(STATE).encode("utf-8"))
        return True
    return False

def handle_post(handler, parsed, payload):
    if parsed.path == "/api/trigger_nod":
        STATE["nod_count"] += 1
        if not STATE["is_recording"]:
            STATE["is_recording"] = True
            msg = "Hochement 1 détecté : Début de l'enregistrement audio..."
        else:
            STATE["is_recording"] = False
            transcript = payload.get("text", "Message vocal capturé via Ray-Ban Meta et envoyé.")
            STATE["last_transcript"] = transcript
            STATE["last_sent_time"] = "À l'instant"
            msg = "Hochement 2 détecté : Enregistrement stoppé, transcription Whisper et envoi WhatsApp !"
        
        handler.send_response(200)
        handler.send_header("Content-Type", "application/json")
        handler.end_headers()
        handler.wfile.write(json.dumps({"message": msg, "state": STATE}).encode("utf-8"))
        return True
    return False


class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "healthy", "service": "RayBan_VoiceNod", "port": PORT}).encode("utf-8"))
            return
        if handle_get(self, parsed):
            return
        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        content_len = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_len).decode("utf-8") if content_len > 0 else "{}"
        try:
            payload = json.loads(body)
        except Exception:
            payload = {}
        if handle_post(self, parsed, payload):
            return
        self.send_response(404)
        self.end_headers()

if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    os.chdir(BASE_DIR)
    with socketserver.TCPServer(("", PORT), CustomHandler) as httpd:
        print(f"[RayBan VoiceNod] Serveur actif sur http://localhost:{PORT}")
        httpd.serve_forever()
