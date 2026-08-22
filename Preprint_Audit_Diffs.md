# Preprint audit and the [22] swap — 2026-08-22

Standing constraint added to `CLAUDE.md` this session: **peer-reviewed sources only, no
preprints.** Software and datasets that the work uses are cited as artifacts and are not
covered by the rule (see the exceptions listed below).

## Audit of all 47 references

**Result: [22] ToneUnit was the only preprint-only entry.** It is replaced below.

| tier | how established | entries |
|---|---|---|
| `VERIFIED-BY-EXECUTION` (primary index, this session) | DBLP shows **CoRR only**, no conference/journal version; the Interspeech 2024 proceedings index in the ISCA Archive contains no such paper | **[22] Tao et al., ToneUnit** — preprint-only, REMOVED |
| `VERIFIED-BY-EXECUTION` | DBLP: `ICASSP 2025, pp. 1–5` **plus** a CoRR entry (`abs/2501.12501`) — the published version exists | [9] Tran et al. — stays |
| `VERIFIED-BY-EXECUTION` | ISCA Archive lists it under *Synthetic Data's Transformative Role in Foundational Speech Models* (SynData4GenAI 2024), Kos, Greece, 31 Aug 2024. DBLP indexes only the CoRR copy because it does not cover that workshop — absence from DBLP is not evidence of non-publication | **[42] Hilmes et al.** — workshop paper with ISCA proceedings, **stays**; the user's reading is correct |
| local primary evidence | Zotero item types over all 46 exported records: 21 journalArticle, 18 conferencePaper, 2 book, 3 webpage, 1 dataset, **1 preprint** — the single preprint is ToneUnit | the other 43 matched records |
| prior verification, recorded | Stage 2.5 Phase A verified 31/31 references for existence and bibliographic accuracy (2026-08-13); the LP remediation re-read [7], [40] and [41] in full (2026-08-21) | [1]–[21], [23]–[41], [43]–[47] |

**Artifact citations, deliberately outside the peer-review rule:** [11] LATIC (IEEE DataPort
dataset — the corpus under study), [29] Piper (GitHub — the TTS system used), and arguably
[30] librosa (SciPy proceedings, reviewed). None is a preprint; each is the thing itself.

**Metadata defects found in the Zotero library while auditing** (do not affect the manuscript):
three records are typed `webpage` — [10] FMFCC-A, a duplicate of [32] LoRA-Whisper, and a
Semantic Scholar page capture duplicating [2] Lugosch; [26] wav2vec 2.0 is typed `book`.
Three manuscript references have no Zotero record at all: **[29] Piper, [30] librosa,
[47] L2-GEN**. Corpus coverage is therefore 44 of 47.

---

## The [22] replacement

**Removed.** Tao D, Tan D, Yeung Y T, Chen X and Lee T 2024 *ToneUnit: A speech discretization
approach for tonal language speech synthesis* arXiv:2406.08989 — arXiv and an OpenReview
submission only.

**Added.** Zhu J 2020 *Probing the phonetic and phonological knowledge of tones in Mandarin TTS
models* Proc. Speech Prosody 2020 (Tokyo, Japan: ISCA) pp 930–4,
doi:10.21437/SpeechProsody.2020-190 — peer-reviewed ISCA conference; the DOI resolves to the
ISCA Archive record.

**Verified against the full text, not a search summary.** The PDF was downloaded and read.
What it supports, quoted:

- *"Controlled stimuli for testing tonal coarticulation and tone sandhi in Mandarin were fed
  into Tacotron 2 and WaveGlow"* — a standard neural TTS, probed directly.
- *"both baseline Tacotron 2 and Tacotron 2 with BERT embeddings capture the surface tonal
  coarticulation patterns well but fail to consistently apply the Tone-3 sandhi rule to novel
  sentences"*.
- *"On average, Tacotron 2 with BERT made 0.92 mistakes per phrase, while the baseline
  Tacotron 2 had 1.31 mistakes per phrase."*
- *"Both models perform nearly equally poorly on trisyllabic words … with mistakes unlikely to
  be made by native speakers."*
- *"In long sentences, most tonal errors arise from changing tones at incorrect syntactic
  boundaries rather than not changing tones at all."*
- *"listeners were asked to judge whether there were Tone-3 sandhi errors in the speech samples
  while ignoring any acoustic artifacts not related to lexical tones"* — the errors scored are
  tonal, on syllables that are otherwise correct.
- *"Tacotron 2 models, though capable of generating highly natural speech (including prosodic
  contours), still could not be used as a model for categorical Tone-3 sandhi in Mandarin."*

**What it does NOT support, and is therefore not claimed:** the paper says nothing about MDD,
CAPT, or training data for mispronunciation detection. The old sentence attributed the
"required for MDD training" inference to the cited work; the new sentence states the finding
and draws that inference in our own voice.

### Diff — body, paragraph [42]

**BEFORE**

> However, for tonal languages, a specific challenge arises: "Tone Shift." As noted by Tao et al. (2024) in their "ToneUnit" framework [22], standard TTS models may generate the correct base syllable but fail to produce the precise, context-appropriate tone contour required for MDD training.

**AFTER**

> However, for tonal languages a specific challenge arises: a synthesized syllable can be segmentally correct while carrying the wrong tone. Probing Tacotron 2 with controlled Mandarin stimuli, Zhu [22] found that it reproduces surface tonal coarticulation closely but fails to apply the context-dependent Tone-3 sandhi rule to novel phrases, averaging 0.92–1.31 tonal errors per phrase — unreliability at exactly the level a tone-error detector must be trained on.

Paragraph 129 → 153 words (+24).

### Diff — reference list entry

**BEFORE**

> [22] Tao D, Tan D, Yeung Y T, Chen X and Lee T 2024 ToneUnit: A speech discretization approach for tonal language speech synthesis arXiv preprint arXiv:2406.08989

**AFTER**

> [22] Zhu J 2020 Probing the phonetic and phonological knowledge of tones in Mandarin TTS models Proc. Speech Prosody 2020 (Tokyo, Japan: ISCA) pp 930–4

### Diff — hyperlink relationship (invisible in the text layer)

The title in a reference entry is a hyperlink. Rewriting the visible text alone would have left
the link pointing at the removed paper.

> `rId28`  BEFORE `https://doi.org/10.48550/ARXIV.2406.08989`
> `rId28`  AFTER  `https://doi.org/10.21437/SpeechProsody.2020-190`

Numbering is unchanged: [22] is still first cited in the same sentence, so citation order holds
and no renumbering is required.
