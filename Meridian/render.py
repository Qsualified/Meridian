"""Windows entry point. The Blender worker reads the same settings on dry and live runs."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import errno
import msvcrt

root=Path(__file__).resolve().parent
scene=root/"Meridian.blend"
p=argparse.ArgumentParser(description="Render the Meridian continuous flight")
p.add_argument("--start",type=int,default=1)
p.add_argument("--end",type=int,default=3600)
p.add_argument("--samples",type=int,default=96)
p.add_argument("--output",type=Path,default=root/"Render"/"V14")
p.add_argument("--dry-run",action="store_true")
p.add_argument("--frames-only",action="store_true")
p.add_argument("--stills",nargs="+",type=int,metavar="FRAME",help="Render only these individual PNGs, e.g. --stills 1 463 965 3600")
args=p.parse_args()
if args.stills:
    if (args.start,args.end)!=(1,3600) or not all(1<=i<=3600 for i in args.stills):
        p.error("--stills takes frames 1..3600 and cannot be combined with a frame range")
    args.stills=list(dict.fromkeys(args.stills))
    args.frames_only=True
if not (1<=args.start<=args.end<=3600 and 1<=args.samples<=4096):
    p.error("Require 1 <= start <= end <= 3600, and 1..4096 samples")
# One Windows renderer per project. The OS releases the byte-range lock on
# exit, including a cancelled render, leaving the cached PNGs available.
ownership=(root/".render.lock").open("a+b")
ownership.seek(0)
try:
    msvcrt.locking(ownership.fileno(),msvcrt.LK_NBLCK,1)
except OSError as error:
    if error.errno != errno.EACCES:
        raise
    sys.exit("Meridian is already rendering. A second job was not started.")

folder=args.output.resolve()
helper=Path.home()/".codex/skills/blender-steam/scripts/run_blender.ps1"
ffmpeg=shutil.which("ffmpeg")
if not args.frames_only and not ffmpeg:
    import imageio_ffmpeg
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
if not args.frames_only:
    from develop import stabilized_frames
worker=root/"worker.py"
if helper.is_file() and not os.environ.get('BLENDER_EXE'):
    cmd=["powershell.exe","-NoProfile","-ExecutionPolicy","Bypass","-File",str(helper),"-ScriptPath",str(worker)]
else:
    exe=os.environ.get("BLENDER_EXE") or shutil.which("blender")
    if not exe:
        sys.exit("Set BLENDER_EXE to the full path of Blender 5.3")
    cmd=[exe,"--background","--factory-startup","--python-exit-code","1","--python",str(worker)]
with scene.open('rb') as stream:
    digest=hashlib.file_digest(stream,'sha256').hexdigest()
print("Meridian | scene SHA-256",digest,"| output",folder,flush=True)
job=dict(vars(args),output=str(folder),scene=str(scene),sha256=digest)
env=dict(os.environ,MOON_JOB=json.dumps(job))
subprocess.run(cmd,env=env,check=True,cwd=root)
if not args.frames_only:
    target=folder/f"Meridian_{args.start:04d}-{args.end:04d}.mp4"
    temp=target.with_suffix(".partial.mp4")
    command=[ffmpeg,"-v","error","-stats","-xerror","-y","-f","rawvideo",
             "-pixel_format","bgr24","-video_size","1280x720","-framerate","60","-i","pipe:0",
             "-frames:v",str(args.end-args.start+1),"-an","-c:v","libx264",
             "-preset","medium","-threads","3","-crf","13","-pix_fmt","yuv420p",
             "-vf","scale=out_color_matrix=bt709","-colorspace","bt709",
             "-color_trc","bt709","-color_primaries","bt709","-movflags","+faststart",str(temp)]
    if args.dry_run:
        subprocess.run([ffmpeg,"-version"],stdout=subprocess.DEVNULL,check=True)
        print("Dry encode:",subprocess.list2cmdline(command))
    else:
        print("Encoding motion-compensated exposures. The source PNGs are retained.",flush=True)
        with subprocess.Popen(command,stdin=subprocess.PIPE) as encode:
            with encode.stdin as stream:
                for image in stabilized_frames(folder,args.start,args.end):
                    stream.write(memoryview(image))
        if encode.returncode:
            raise subprocess.CalledProcessError(encode.returncode,command)
        temp.replace(target)
        print(target)
