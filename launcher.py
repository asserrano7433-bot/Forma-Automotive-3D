"""Launch the local web UI with the installed interpreter."""
import threading,time,urllib.request,webbrowser
def main():
    from web_interface import main as serve
    def open_when_ready():
        url='http://127.0.0.1:8765'
        for _ in range(60):
            try:
                with urllib.request.urlopen(url,timeout=1) as response:
                    if response.status==200:
                        webbrowser.open(url); return
            except OSError: pass
            time.sleep(1)
        print('Server did not respond on port 8765',flush=True)
    threading.Thread(target=open_when_ready,daemon=True).start()
    serve()
if __name__=='__main__': main()
