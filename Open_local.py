"""Serve only the adjacent, trusted Start.html on a local ephemeral port."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import webbrowser


def main():
    path = Path(__file__).resolve().with_name('Start.html')
    if path.is_symlink() or not path.is_file():
        raise SystemExit('Extract this file alongside Start.html before opening.')
    page = path.read_bytes()

    class Page(BaseHTTPRequestHandler):
        timeout = 10

        def do_GET(self):
            if (self.headers.get_all('Host') != [f'127.0.0.1:{self.server.server_port}']
                    or self.path not in ('/', '/Start.html')):
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(page)))
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('X-Frame-Options', 'DENY')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(page)

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(('127.0.0.1',42861), Page) as server:
        url = f'http://127.0.0.1:{server.server_port}/'
        print(url, '· Ctrl-C to stop', flush=True)
        if '--no-browser' not in sys.argv:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
