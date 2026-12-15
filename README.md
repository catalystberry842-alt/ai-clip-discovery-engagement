# AI Clip Discovery and Engagement

**December 15, 2026 public research preview.** The Codex skill is installable. The research is partial and the public release gate did not pass: 122 of 200 distinct qualifying clips with 50,000+ X post views, 82 lower-view comparisons (14 of 50 provisional matched controls), and 10 held-out source videos for a transcript-based pilot. The pack does not establish an engagement lift or make calibrated predictions.

Start with the skill, the [scoring rubric](references/engagement-scoring.md) and the [recommendation format](references/output-format.md). The [data coverage summary](research/coverage.json) and [validation notes](tests/README.md) show what was actually tested or verified. X post views are not video plays. Original-video anchors, comments, and rights were not available for every clip; blanks are intentional. No raw clips or full third-party transcripts are distributed.

Install from GitHub:
```sh
npx skills add catalystberry842-alt/ai-clip-discovery-engagement -a codex
```

Or, if you downloaded and unpacked the folder, install locally:
```sh
npx skills add ./ai-clip-discovery-engagement -a codex
```

Try: “Find three overlooked AI moments for X from original long-form YouTube episodes, preserving context and providing exact source timestamps. Show all nine score components.”

The optional renderer uses Python, FFmpeg and FFprobe. It accepts only authorized local files and an edit plan of the form `{"clips":[{"id":"my-clip","start":120,"hook":121,"payoff":143,"end":145,"format":"source"}]}`. It does not obtain permission, download a YouTube source or post to X.

The handoff includes [three publishing routes](references/publishing-routes.md): an eligible native X clip, a render of cleared footage, or a timestamped source link. The skill does not publish by itself.
