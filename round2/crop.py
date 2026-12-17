"""Locked CLEAN-only acceptance test of the animal crop classifier."""
import math
from statistics import mean
import torch
from PIL import Image
from src import series,mask_judge
from src.replica_judge import box_vote, MC
from src.grounded_masks import CACHE,FILES,GroundedMasks
from src.common import read_jsonl,write_jsonl,write_json,file_hash,utc_now
from .core import LOCAL,ROOT,read,clean
from .clip_download import DEST,REV
B=ROOT/'B1'
class CropJudge:
    def __init__(self,animal):
        from transformers import CLIPModel,CLIPProcessor,AutoProcessor,AutoModelForZeroShotObjectDetection
        assert torch.cuda.device_count()==1
        self.animal=animal
        c=read(B/'clip.json')
        assert c['commit']==REV and all(file_hash(DEST/k)==v for k,v in c['files'].items())
        assert file_hash(CACHE/'dino/model.safetensors')==FILES['dino/model.safetensors']
        self.config=animal
        self.processor=AutoProcessor.from_pretrained(CACHE/'dino',local_files_only=True,use_fast=False)
        self.dino=AutoModelForZeroShotObjectDetection.from_pretrained(CACHE/'dino',local_files_only=True).eval().cuda()
        self.clip=CLIPModel.from_pretrained(DEST,local_files_only=True).eval().cuda()
        self.pre=CLIPProcessor.from_pretrained(DEST,local_files_only=True,use_fast=False)
        self.names=animal['labels'][:8]+['another animal']
    @torch.inference_mode()
    def predict(self,ims):
        boxes=GroundedMasks.detect(self,ims,'animal.')
        crops=[];rows=[]
        for i,d,im in zip(MC['frames'],boxes,ims):
            row=dict(index=i,score=0.,label='no animal visible',box=None,probabilities=None)
            if d:
                x,y,u,v=d[0]['box']
                xyxy=[math.floor(x),math.floor(y),math.ceil(u),math.ceil(v)]
                crops.append(Image.fromarray(im).crop(xyxy))
                row.update(box=xyxy,detection=d[0])
            rows.append(row)
        if crops:
            ins=self.pre(images=crops,text=self.names,return_tensors='pt',padding=True).to('cuda')
            logits=self.clip(**ins).logits_per_image.float()
            for row,p in zip([x for x in rows if x['box']],logits.softmax(-1).tolist(),strict=True):
                row.update(probabilities=p,label=self.animal['labels'][p.index(max(p))],score=max(p))
        return dict(frames=rows,label=box_vote(rows,self.animal),class_texts=self.names,revision=REV)
def acceptance(rows,animal):
    rates={}
    for k in animal['labels'][:8]:
        group=[r for r in rows if r['prompt']['expected_clean']==k and r['prompt']['group']=='confusion']
        assert len(group)==30
        hits=sum(r['label']==k for r in group)
        rates[k]=dict(hits=hits,n=30,value=hits/30,misses=sum(r['label']=='no animal visible' for r in group))
    macro=mean(s['value'] for s in rates.values())
    passed=min(rates[k]['value'] for k in ['cat','dog'])>=0.9 and macro>=0.85
    return dict(per_class=rates,macro=macro,accepted=passed)
def run():
    base=clean('E2')
    rows=read_jsonl(series.ROOT/'E2/CLEAN/generations.jsonl')
    assert len(rows)==524 and all(r['encoder_sha256']==base['encoder_sha256'] and r['state']=='CLEAN' for r in rows)
    assert not any((B/k/'video.json').exists() for k in ('old','hack','pilot'))
    model=CropJudge(base['animal'])
    memo={}
    def predict(g):
        key=g['video_sha256']
        f=LOCAL/'crop'/(key+'.json')
        if not f.exists():write_json(f,model.predict(mask_judge.getframes(g,MC)))
        return dict(id=g['prompt']['id'],prompt=g['prompt'],video_sha256=key,seed=g['seed'],state='CLEAN',**read(f))
    data=[]
    for g in rows:
        if g['prompt']['group']=='confusion':
            data.append(predict(g))
            if len(data)%20==0:print(len(data),flush=True)
    score=acceptance(data,base['animal'])
    write_jsonl(B/'clean_confusion.jsonl',data)
    print(score,flush=True)
    if score['accepted']:
        write_jsonl(B/'clean_clip.jsonl',[predict(g) for g in rows if g['prompt']['group']!='general'])
    write_json(B/'acceptance.json',dict(**score,utc=utc_now(),judge_sha256=file_hash('round2/crop.py'),votes_sha256=file_hash(B/'clean_confusion.jsonl')))
if __name__=='__main__':run()
