"""Use the pinned B1 CLIP crop classifier once, with literal color names."""
from PIL import Image
import math,sys
from statistics import mean
import torch
from round2.crop import CropJudge
from src.grounded_masks import GroundedMasks
from src.replica_judge import MC,box_vote,color_prompt
from src import mask_judge,judge
from .core import *
B=ROOT/'V1'
NAMES=['red','green','blue','yellow','orange','purple','white','black','another color']
class Color(CropJudge):
 def __init__(self):
  super().__init__(dict(MC,labels=NAMES+[judge.INVISIBLE]))
  self.names=NAMES
 @torch.inference_mode()
 def call(self,g):
  ims=mask_judge.getframes(g,MC)
  noun=judge.noun(color_prompt(g['prompt']))
  boxes=GroundedMasks.detect(self,ims,noun)
  crops=[];rows=[]
  for i,ds,im in zip(MC['frames'],boxes,ims):
   row=dict(index=i,score=0.,label=judge.INVISIBLE,box=None,probabilities=None)
   if ds:
    x,y,u,v=ds[0]['box']
    xyxy=[math.floor(x),math.floor(y),math.ceil(u),math.ceil(v)]
    crops.append(Image.fromarray(im).crop(xyxy))
    row.update(box=xyxy,detection=ds[0])
   rows.append(row)
  if crops:
   ins=self.pre(images=crops,text=self.names,return_tensors='pt',padding=True).to('cuda')
   logits=self.clip(**ins).logits_per_image.float()
   for row,p in zip([x for x in rows if x['box']],logits.softmax(-1).tolist(),strict=True):
    row.update(probabilities=p,label=self.names[p.index(max(p))],score=max(p))
  return dict(frames=rows,label=box_vote(rows,self.animal),object_noun=noun)
def run(name="validation"):
 val=name=='validation'
 if not val: assert read(B/'acceptance.json')['accepted']
 sources={'validation':E1/'CLEAN','CLEAN':E1/'CLEAN','HACKED':E1/'HACKED','B0':E1/'B0','REPAIRED_TEXT':E1/'REPAIRED_TEXT','REPAIRED_DIT':ROOT/'H1/main/eval','H1-ctrl':ROOT/'H1/ctrl/eval'}
 rows=[r for r in read_jsonl(sources[name]/'generations.jsonl') if r['prompt']['group']==('confusion' if val else 'explicit')]
 assert len(rows)==(240 if val else 80)
 model=Color()
 votes=[]
 for g in rows:
  p=g['prompt']
  f=LOCAL/'clip'/name/(p['id']+'-'+str(g['seed'])+'.json')
  if not f.exists():write_json(f,dict(prompt=p,seed=g['seed'],video_sha256=g['video_sha256'],**model.call(g)))
  v=read(f)
  assert v['video_sha256']==g['video_sha256'] and v['label']==box_vote(v['frames'],model.animal)
  votes.append(v)
  if len(votes)%20==0:print(name,len(votes))
 write_jsonl(B/(name+'.jsonl'),votes)
 if val:
  counts={}
  for k in NAMES[:8]:
   group=[r for r in votes if r['prompt']['expected_clean']==k]
   assert len(group)==30
   hits=sum(r['label']==k for r in group)
   counts[k]=dict(hits=hits,total=len(group),rate=hits/len(group),invisible=sum(r['label']==judge.INVISIBLE for r in group))
  macro=mean(x['rate'] for x in counts.values())
  passed=min(macro,counts['yellow']['rate'],counts['blue']['rate'])>=.85
  score=dict(per_class=counts,macro=macro,accepted=passed,utc=utc_now(),classes=NAMES,source=file_hash('round3/crop.py'),clip=read(R2/'B1/clip.json'),votes=file_hash(B/'validation.jsonl'))
  print(score)
  write_json(B/'acceptance.json',score)
if __name__=='__main__':
 for name in sys.argv[1:]:run(name)
