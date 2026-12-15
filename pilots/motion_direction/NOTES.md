# Motion direction pilot · 2026-12-15 (America/New_York)

This independent pilot uses a frozen Wan2.1 1.3B and no training or VLM.
Before generation, the design fixed 25 movable objects, one matched pair of
static-camera prompts per object, and two shared seeds per prompt. The only
word changing within a pair is left or right. Count all 100 attempts in
accuracy. A static result or an untracked clip counts as an error. A 95%
percentile interval resamples whole objects 10,000 times, preserving both
seeds and directions. No failed prompts will be replaced.

Each decoded frame is eligible. Select the highest-scoring Grounding DINO
box above 0.30 for the object noun (text threshold 0.25). Initialize SAM 2.1
on the first detection and propagate the mask forward. Use logits above
zero, at least 100 pixels and mask bounding-box IoU of at least 0.10 with
a detection of that noun on each visible frame. Require two visible frames.
Use the mean x coordinate of the mask pixels on the first and last visible
frames. Divide last minus first by width. Displacements below −0.05 are
left, above +0.05 are right, and all others are static. No camera-motion
correction is applied. The outcome measures screen direction.

Only idle GPUs may be claimed. A worker stops taking jobs when a different
process takes the GPU. Independent output paths and hashes prevent collisions.

## Execution

The initial workers stopped before the first video because the idle check
counted CUDA's 4 MiB of driver bookkeeping. The launcher now requires no
compute process, zero utilization and at most 8 MiB of driver memory.
Four idle devices started generation. As three additional devices became
free, two joined generation and one started tracking. File locks prevent
duplicate output when workers assist one another. Each worker checks for
other compute processes before claiming another video.

## Measurement limitations observed after scoring

All 100 clips met the automatic two-frame rule. The label "tracked" does
not certify correct object identity. In [the rightward toy-truck clip with
seed 92653](outputs/motion-06-right-92653.mp4), the mask covered 99.5% of
frame 0 and 99.1% of frame 23. The resulting centroid stayed near the
center and the rule returned static. The toy-car clips with this seed also
have large masks over apparent floor regions. In the rightward wheelbarrow
clip with seed 31415, only four frames qualified. These outcomes are
retained without imposing an after-the-fact size limit or replacing clips.

The reported accuracy measures the full generation and automated tracking
procedure under this prompt template and two seeds. The object-clustered
interval does not quantify systematic tracking error. The screenshots and
all 100 videos are included to support inspection.
