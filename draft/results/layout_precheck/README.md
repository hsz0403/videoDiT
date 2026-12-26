# Initial camera implementation · superseded

[Why the motion camera changed](../../CAMERA_CORRECTION.md) · [Initial code and data](https://github.com/hsz0403/videoDiT/tree/2226f782fd63337d28909e84f5cf7ac879970b4f/draft) · [Active design](../v1/cases.jsonl)

These records document the first camera implementation. They do not contribute extra validation observations. Paths inside JSON files record the layout before this directory moved.

- [48 plain clips and scores](plain/REPORT.md) and [24 procedural tuning scores](tune/REPORT.md) were collected during development. The camera differed by task. All motion cases are superseded, regardless of their scores.
- [24 initial test render hashes](test/render.jsonl) and [render log](test/render.log) cover file integrity only. The 12 superseded motion renders remained unscored. The 12 unchanged shadow renders enter the single active validation pass. No trial from this preliminary test manifest was tracked or judged before the camera correction.
- The active release reuses the same shadow cases. To avoid attributing duplicate runs, each GPU worker appears only once in the active accounting, including those that processed initial cases.
