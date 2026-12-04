"""Serve dist/ localmente, incluindo o base path e a página 404."""
import argparse
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from build import ROOT, build


class PreviewHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, base, **kwargs):
        self.base = base
        super().__init__(*args, directory=str(ROOT / "dist"), **kwargs)

    def translate_path(self, request_path):
        if self.base != "/" and request_path.startswith(self.base):
            request_path = "/" + request_path[len(self.base):]
        return super().translate_path(request_path)

    def send_head(self):
        path = urlsplit(self.path).path
        if self.base != "/" and not path.startswith(self.base):
            self.send_error(HTTPStatus.NOT_FOUND)
            return None
        return super().send_head()

    def list_directory(self, path):
        self.send_error(HTTPStatus.NOT_FOUND)
        return None

    def send_error(self, code, message=None, explain=None):
        not_found = ROOT / "dist/404.html"
        if code != HTTPStatus.NOT_FOUND or not not_found.is_file():
            return super().send_error(code, message, explain)
        body = not_found.read_bytes()
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="/")
    parser.add_argument("--port", type=int, default=8780)
    parser.add_argument("--preview-build", action="store_true",
                        help="Servir o build existente, sem regenerar.")
    args = parser.parse_args()
    if not args.preview_build:
        build(ROOT / "dist", args.base)
    handler = partial(PreviewHandler, base=args.base)
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        print(f"Preview local em http://127.0.0.1:{args.port}{args.base}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
