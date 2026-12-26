"""Validate the paired 60p clips on identical motion tracks. All calculations are local."""
from pathlib import Path
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import numpy as np

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from develop import cv,stabilized_frames

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def inspect_video(path,count):
    cap=cv.VideoCapture(str(path))
    assert cap.isOpened() and abs(cap.get(cv.CAP_PROP_FPS)-60)<1e-6
    luminance=[]
    previous=None
    errors=[]
    for i in range(count):
        ok,im=cap.read()
        assert ok and im.shape==(720,1280,3), (path,i)
        errors.append(abs(cap.get(cv.CAP_PROP_POS_MSEC)-i*1000/60))
        y=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
        assert previous is None or not np.array_equal(previous,y),(path,i)
        previous=y
        luminance.append(float(y.mean()))
    assert not cap.read()[0] and max(errors)<.002, path
    cap.release()
    return dict(file=path.name,sha256=digest(path),size=path.stat().st_size,frames=count,
                fps=60,width=1280,height=720,adjacent_duplicates=0,
                max_pts_error_ms=round(max(errors),7),
                peak_mean_luma_step=round(float(np.abs(np.diff(luminance)).max()),4))

def raw_control(folder,lo,hi,target):
    ffmpeg=shutil.which('ffmpeg')
    if not ffmpeg:
        import imageio_ffmpeg
        ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    partial=target.with_suffix('.partial.mp4')
    # Same input pixel order, time base, threads and colour conversion as render.py.
    command=[ffmpeg,'-v','error','-xerror','-y','-f','rawvideo',
             '-pixel_format','bgr24','-video_size','1280x720','-framerate','60','-i','pipe:0',
             '-frames:v',str(hi-lo+1),'-an','-c:v','libx264','-preset','medium','-threads','3',
             '-crf','13','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709',
             '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
             '-movflags','+faststart',str(partial)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as process:
        with process.stdin as stream:
            for frame in range(lo,hi+1):
                image=cv.imread(str(folder/f'{frame:04d}.png'))
                assert image.shape==(720,1280,3)
                stream.write(memoryview(image))
    if process.returncode:
        raise subprocess.CalledProcessError(process.returncode,command)
    partial.replace(target)

def analyse(source,lo,hi,raw,movie,target):
    # Use the raw PNG for all tracks. Reject inconsistent motion, occlusions
    # and sharp accelerations before measuring either version.
    areas={'whole':(8,8,1272,712)}
    if 1679<=lo and hi<=1798:
        areas.update(rim=(954,28,1264,365),rail=(34,218,866,409),
                     fixtures=(14,58,419,218),utilities=(14,472,407,706))
    if 1300<=lo<=1450:
        areas.update(glovebox=(251,136,1044,605),fingers=(474,430,840,612))
    if 1060<=lo<=1170:
        areas.update(hatch=(329,68,944,669))
    if 200<=lo<=275:
        areas.update(slot=(260,121,1190,700))
    tables={k:[] for k in areas}
    options=dict(winSize=(21,21),maxLevel=3,
                 criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,20,.01))
    clip_a=cv.VideoCapture(str(raw))
    clip_b=cv.VideoCapture(str(movie))
    images=[]
    rows=[]
    moments=[]
    kernel=np.ones((5,5),'u1')
    versions=['png','develop','raw_mp4','developed_mp4']
    for frame,developed in enumerate(stabilized_frames(source,lo,hi),lo):
        original=cv.imread(str(source/f'{frame:04d}.png'))
        a_ok,a=clip_a.read()
        b_ok,b=clip_b.read()
        assert a_ok and b_ok
        if frame in (lo,hi):
            assert np.array_equal(original,developed)
        stack=[cv.cvtColor(rgb,cv.COLOR_BGR2GRAY) for rgb in (original,developed,a,b)]
        change=cv.absdiff(stack[0],stack[1])
        moments.append([change.mean(),(change>5).mean(),(change>12).mean(),np.square(change.astype('f')).mean()])
        images.append(stack)
        if len(images)<3:
            continue
        middle=images[1][0]
        pts=cv.goodFeaturesToTrack(middle,5000,.0015,6,blockSize=3).reshape(-1,2)
        valid=np.ones(len(pts),bool)
        loc=[]
        for neighbour in (images[0][0],images[2][0]):
            uv,ok,_=cv.calcOpticalFlowPyrLK(middle,neighbour,pts,None,**options)
            inv,back,_=cv.calcOpticalFlowPyrLK(neighbour,middle,uv,None,**options)
            valid&=(ok[:,0]>0)&(back[:,0]>0)&(np.linalg.norm(inv-pts,axis=1)<.42)
            valid&=(uv[:,0]>8)&(uv[:,0]<1272)&(uv[:,1]>8)&(uv[:,1]<712)
            loc.append(uv)
        valid&=np.linalg.norm(pts-.5*(loc[0]+loc[1]),axis=1)<.85
        loc.insert(1,pts)
        x,y=pts.astype('i').T
        signals=[]
        contrasts=[]
        for j in range(4):
            values=[]
            for group,points in zip(images,loc):
                soft=cv.GaussianBlur(group[j].astype('f'),(7,7),1.23)
                values.append(cv.remap(soft,points[None],None,cv.INTER_CUBIC)[0])
            signals.append(np.abs(values[1]-(values[0]+values[2])*.5))
            im=images[1][j]
            contrasts.append((cv.dilate(im,kernel)-cv.erode(im,kernel))[y,x])
        for key,(x0,y0,x1,y1) in areas.items():
            mask=valid&(contrasts[0]>36)&(x>=x0)&(x<x1)&(y>=y0)&(y<y1)
            if not mask.any():
                continue
            samples=np.array(signals+contrasts)[:,mask]
            tables[key].append(samples)
            row=dict(frame=frame-1,region=key,tracks=int(mask.sum()))
            for version,signal in zip(versions,signals):
                peak=int(np.where(mask,signal,-1).argmax())
                row[version+'_p95']=round(float(np.percentile(signal[mask],95)),3)
                row[version+'_peak']=round(float(signal[peak]),3)
                row[version+'_x']=int(x[peak])
                row[version+'_y']=int(y[peak])
            rows.append(row)
        images.pop(0)
    clip_a.release()
    clip_b.release()
    assert len(moments)==hi-lo+1
    with target.with_suffix('.csv').open('w',newline='',encoding='utf8') as fp:
        writer=csv.DictWriter(fp,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    change,over5,over12,mse=np.mean(moments,0)
    result=dict(frames=hi-lo+1,start=lo,end=hi,mean_change=round(float(change),4),
                over5_percent=round(float(over5*100),4),over12_percent=round(float(over12*100),4),
                order=versions,areas=areas,regions={})
    for key,items in tables.items():
        if not items:
            result['regions'][key]={'pairs':0}
            continue
        matrix=np.concatenate(items,axis=1)
        result['regions'][key]=dict(pairs=matrix.shape[1],windows=len(items),
            contrast_mean=[round(float(v.mean()),3) for v in matrix[4:]],
            p95=[round(float(np.percentile(v,95)),4) for v in matrix[:4]],
            p99=[round(float(np.percentile(v,99)),4) for v in matrix[:4]],
            over8_percent=[round(float(np.mean(v>8)*100),4) for v in matrix[:4]])
    return result

def main():
    if len(sys.argv)!=3:
        raise SystemExit('Usage: python Source/clipcheck.py path_to_negatives S1|Entry|Lab|Hall')
    source=Path(sys.argv[1]).resolve()
    group=sys.argv[2]
    lo,hi={"S1":[216,287],"Entry":[1110,1169],"Lab":[1384,1443],"Hall":[1679,1798]}[group]
    signature=json.loads((source/'settings.json').read_text(encoding='utf8'))
    assert signature['sha256']==digest(root/'Meridian.blend') and signature['samples']==96
    clip=source/f'Meridian_{lo:04d}-{hi:04d}.mp4'
    dest=root/'Samples'/'V14'/'Motion'
    logs=root/'Review'/'V14'/'Metrics'
    logs.mkdir(parents=True,exist_ok=True)
    dest.mkdir(parents=True,exist_ok=True)
    name=f'{group}_{lo:04d}-{hi:04d}'
    raw=dest/(name+'_raw.mp4')
    movie=dest/(name+'_developed.mp4')
    result_path=logs/f'{name}.json'
    checksums={f'{i:04d}.png':digest(source/f'{i:04d}.png') for i in range(lo,hi+1)}
    raw_control(source,lo,hi,raw)
    shutil.copy2(clip,movie)
    checks=[inspect_video(video,hi-lo+1) for video in (raw,movie)]
    result=analyse(source,lo,hi,raw,movie,result_path)
    assert all(digest(source/file)==value for file,value in checksums.items())
    result.update(clips=checks,signature=signature,exposures=checksums)
    result_path.write_text(json.dumps(result,indent=2),encoding='utf8')
    print(name,result['regions']['whole'],flush=True)

if __name__=='__main__':
    main()
