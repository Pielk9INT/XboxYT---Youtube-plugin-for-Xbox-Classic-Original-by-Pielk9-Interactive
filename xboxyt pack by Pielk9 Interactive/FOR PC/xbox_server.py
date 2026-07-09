import http.server
import socketserver
import urllib.parse
import subprocess
import json

PORT = 8080

class XboxProxyHandler(http.server.BaseHTTPRequestHandler):
    
    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        
        if parsed_url.path == '/search':
            query_params = urllib.parse.parse_qs(parsed_url.query)
            search_query = query_params.get('q', [''])[0]
            
            print(f"[PC] Szukam w YouTube dla Xboxa: {search_query}")
            
            cmd = [
                './yt-dlp.exe', 
                f'ytsearch5:{search_query}', 
                '--dump-json', 
                '--flat-playlist'
            ]
            
            try:
                result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
                lines = result.stdout.strip().split('\n')
                
                videos = []
                for line in lines:
                    if not line: continue
                    data = json.loads(line)
                    videos.append({
                        'title': data.get('title'),
                        'id': data.get('id'),
                        'duration': data.get('duration')
                    })
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(videos).encode('utf-8'))
                
            except Exception as e:
                self.send_error(500, f"Blad wyszukiwania: {str(e)}")

        elif parsed_url.path == '/stream':
            query_params = urllib.parse.parse_qs(parsed_url.query)
            video_id = query_params.get('id', [''])[0]
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            
            print(f"[PC] Xbox odpala film ID: {video_id}. Rozpoczynam transkodowanie...")
            
            self.send_response(200)
            self.send_header('Content-Type', 'video/x-msvideo')
            self.end_headers()
            
            get_url_cmd = ['./yt-dlp.exe', '-g', '-f', 'worst', video_url]
            try:
                direct_url = subprocess.check_output(get_url_cmd, text=True).strip().split('\n')[0]
                
                ffmpeg_cmd = [
                    './ffmpeg.exe',
                    '-i', direct_url,
                    '-vcodec', 'mpeg4',
                    '-vtag', 'XVID',
                    '-b:v', '1200k',
                    '-vf', 'scale=640:-2',
                    '-acodec', 'libmp3lame',
                    '-b:a', '128k',
                    '-f', 'avi',
                    'pipe:1'
                ]
                
                proc = subprocess.Popen(ffmpeg_cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
                
                try:
                    while True:
                        data = proc.stdout.read(4096)
                        if not data:
                            break
                        self.wfile.write(data)
                except Exception as net_err:
                    print("[PC] Xbox rozlaczyl sie lub przerwal ogladanie.")
                finally:
                    proc.terminate()
                    
            except Exception as e:
                print(f"[PC] Blad podczas transkodowania: {e}")

with socketserver.TCPServer(("", PORT), XboxProxyHandler) as httpd:
    print(f"[SERWER PC] Dziala na porcie {PORT}. Czekam na Xboxa...")
    httpd.serve_forever()