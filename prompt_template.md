# Curation Prompt Template

A record of the prompts and workflow used to curate an emotionally-ordered playlist using Claude.
The approach is human-in-the-loop by design - the prompts structure the collaboration, but the
curation quality comes from iterative feedback.

---

## Initial Prompt

```
I have a playlist (tracks.txt) and I've fetched the lyrics for all of them and prepared a JSON
with the lyrics and song titles and artists (songs.json).

My goal is to arrange the songs in an emotional order to curate a playlist that goes through
[describe your arc - e.g. "the stages of depression and recovery"].

Something like:
1. [Stage 1]
2. [Stage 2]
3. [Stage 3]
...

I'm not 100% sure about the order or stages, feel free to propose your input.

Some songs might not fit the arc at all or might be hard to place to a specific stage - those
should be added to an "unsorted" bucket and we'll work on them together.

Let's work on this step by step, iteratively.
```

---

## Stage Refinement

After Claude proposes or you agree on stages, finalize names with:

```
For each of the stages pick an easily understood one-word name, boring simple names like
[example names]. The definition/commentary for the stage can go into an intro section
in the final document.
```

---

## Batch Processing Instructions

Once stages are agreed, give Claude these operating instructions before it starts:

```
Read full lyrics always, do not skip or use truncated output. Process in smaller batches
if needed to avoid truncation. We can work iteratively through the batches step by step -
that also gives me the chance to leave notes for each batch or make corrections.

For each batch, output a table with columns: # | Song | Artist | Stage | Reasoning.
Flag borderline calls explicitly. Save output to an artifact so state is preserved
across turns.
```

---

## What to Expect Per Batch

Claude will process ~10 songs at a time and produce:

| # | Song | Artist | Stage | Reasoning |
|---|------|--------|-------|-----------|
| 1 | Song Title | Artist Name | Stage | Why this song fits here, key lyric quotes. |

After each batch, give corrections before continuing. Examples of useful feedback:
- Stage reassignments: "Song 6 feels more like Recovery to me - it's grief returning unexpectedly."
- Placement notes: "Song 5 should open the Fight phase because of its energy."
- Straddling notes: "Make a note that Song 10 straddles Onset and Depression."
- Skips: "Song 38 doesn't fit the arc, remove it."

---

## Reorganization Pass

Once all songs are classified, ask Claude to group by stage and order within each stage:

```
Please group the songs in [artifact name] by the stages rather than the serial order they
appear in right now. Do not make any other changes except [any specific additions/removals].

Within each stage try to order them according to the notes for each song, and in cases where
notes aren't available order them by how the songs fit into the emotional arc.
```

After this pass, **do the within-stage ordering yourself**. Claude can classify and group;
narrative sequencing within a stage benefits from human taste and judgment.

---

## Key Lessons

- **Full lyrics are non-negotiable.** Without this instruction Claude will skim and misplace songs.
- **Use an artifact.** Explicitly ask Claude to save output to an artifact. This is the working
  document - without it, state lives only in context and degrades across long sessions.
- **Batch size ~10.** Larger batches risk truncation; smaller batches are tedious.
- **The feedback loop is the work.** Stage assignment is ~40% of the effort. Within-stage ordering,
  removal decisions, and edge cases are the rest - and they require your input.
