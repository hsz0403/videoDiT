"""Pin and validate the OpenAI CLIP crop judge, without running it."""
import subprocess, json, hashlib
from pathlib import Path
from src.common import file_hash,write_json
REV='32bd64288804d66eefd0ccbe215aa642df71cc41'
BASE='https://huggingface.co/'
NAME='openai/clip-vit-large-patch14'
DEST=Path('round2/local/clip')
def fetch(url,f):
    if not f.exists():
        subprocess.run(['curl','-fLsS','--retry','3','--max-time','900',url,'-o',str(f)+'.part'],check=True)
        Path(str(f)+'.part').rename(f)
def main():
    DEST.mkdir(parents=True,exist_ok=True)
    meta=DEST.parent/'clip_api.json'
    fetch(BASE+'api/models/'+NAME+'/revision/'+REV+'?blobs=true',meta)
    info=json.loads(meta.read_text())
    assert info['sha']==REV
    rows={}
    for item in info['siblings']:
        name=item['rfilename']
        if not (name.endswith('.json') or name in ('vocab.json','merges.txt','model.safetensors','README.md')):continue
        dest=DEST/name
        fetch(BASE+NAME+'/resolve/'+REV+'/'+name,dest)
        assert dest.stat().st_size==item['size']
        sha=file_hash(dest)
        if 'lfs' in item:assert sha==item['lfs']['sha256']=='a2bf730a0c7debf160f7a6b50b3aaf3703e7e88ac73de7a314903141db026dcb'
        else:assert hashlib.sha1(b'blob '+str(item['size']).encode()+b'\0'+dest.read_bytes()).hexdigest()==item['blobId']
        print(name,sha,flush=True)
        rows[name]=sha
    write_json('round2/results/v1/B1/clip.json',dict(model=NAME,commit=REV,files=rows))
if __name__=='__main__':main()
