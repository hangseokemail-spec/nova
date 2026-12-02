import sys, subprocess, numpy as np, wave, os
src, dst = sys.argv[1], sys.argv[2]
tmp = dst + ".wav"
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",src,"-ac","1","-ar","24000",tmp],check=True)
w=wave.open(tmp); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).copy(); w.close()
win=int(sr*0.02); n=len(x)//win
rms=np.array([np.sqrt(np.mean(x[i*win:(i+1)*win].astype(float)**2)) for i in range(n)])
th=max(rms.max()*0.03, 150)
quiet=rms<th
keep=[]; i=0; MAXQ=int(0.55/0.02); LEAD=int(0.15/0.02)
# 앞뒤 긴 쉼은 0.15초만, 가운데 긴 쉼은 0.55초까지
while i<n:
    j=i
    while j<n and quiet[j]==quiet[i]: j+=1
    if quiet[i]:
        L=j-i; lim = LEAD if (i==0 or j==n) else MAXQ
        keep.append((i, i+min(L,lim)))
    else: keep.append((i,j))
    i=j
y=np.concatenate([x[a*win:b*win] for a,b in keep]+[x[n*win:]])
w=wave.open(tmp,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes()); w.close()
# 2026-12-02 편집인: "할아버지 말이 살짝 느려 답답해" → 높이는 그대로 두고 1.15배 빠르게(TEMPO로 바꿀 수 있어요)
TEMPO=os.environ.get("TEMPO","1.15")
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",tmp,"-filter:a","atempo="+TEMPO,"-ac","1","-b:a","56k",dst],check=True); os.remove(tmp)
print(os.path.basename(src), round(len(x)/sr,1), "->", round(len(y)/sr/float(TEMPO),1))
