import os
from playwright.sync_api import sync_playwright
import time
time.sleep(1)
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome')
 c=b.new_context(http_credentials={'username':'demo','password':os.environ['DR_DEMO']},viewport={'width':1280,'height':900})
 t=c.new_page()
 t.set_default_timeout(12000)
 t.goto('http://127.0.0.1:8765')
 t.wait_for_selector('text=student / Local workspace')
 def snap(i):
  t.screenshot(path=f'shot{i}.png')
 snap(0)
 for i,name in enumerate(['Cloud architecture.txt','Network lab.txt','Systems report.txt'],1):
  t.set_input_files('#pick',{'name':name,'mimeType':'text/plain','buffer':b'Sample coursework for Deadline Rescue'})
  t.get_by_text(name).wait_for()
  snap(i)
 with t.expect_download() as event:
  t.get_by_text('Recover',exact=True).first.click()
 assert event.value.path().read_bytes()==b'Sample coursework for Deadline Rescue'
 t.get_by_text('Recovery verified',exact=True).wait_for()
 snap(4)
 b.close()
import subprocess
import imageio_ffmpeg
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", "1/3", "-i", "shot%d.png", "-vf", "fps=24,format=yuv420p", "-c:v", "libx264", "-movflags", "+faststart", "Deadline_Rescue.mp4"], check=True)
