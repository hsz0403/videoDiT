# Dev metadata correction · 19 December 2026

The first H1 main dev manifest at step 250 copied a Boolean source-token tag from each yellow prompt to its blue counterpart. I found the issue during the first panel, before any checkpoint selection. I paused the dev worker and tokenized all 20 fixed prompts with the pinned Wan tokenizer. All ten yellow prompts contain token 62441. All ten blue prompts exclude it. The [token audit](dev_tokens.jsonl) records each ID sequence.

The original [execution manifest](main/s250/dev/jobs.jsonl) and its hash remain intact. The audit supersedes the ten incorrect tags in that manifest. The collector checks prompt text, noun and expected color before attaching the verified tag to the published generation and judgment rows. Later manifests set it at construction. Resuming reused the existing videos and hashes.

This was a metadata error. The pipeline reads the text and seed. The judges read the object noun and frames. Selection compares the VLM vote with the expected color. No prompt text, object, expected color, video, threshold or decision rule changed.
