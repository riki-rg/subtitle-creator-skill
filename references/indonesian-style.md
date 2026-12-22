# Indonesian Subtitle Style Notes

This is a practical adaptation for personal SRT work, based on Netflix's public Indonesian timed-text guide and general requirements. Netflix's delivery rules are not universal; follow a platform's own spec when one applies. Preserve story-critical meaning and never omit speech merely to satisfy a mechanical limit.

## Defaults to lint against

- Maximum 42 characters per line, at most 2 lines.
- Adult reading speed: at most 17 characters per second; children's content: at most 13 CPS.
- Event duration: usually 5/6 second minimum, 7 seconds maximum. A very short utterance may require judgment; do not stretch it unnaturally without checking video.
- Time cues to the first audible speech frame as closely as practical. Allow a small readable tail when no next cue conflicts, and watch back for shot changes. Keep at least a small gap between adjacent cues; use the exact frame rules only when delivering against a known frame-rate specification.
- Count spaces and punctuation in line width and CPS; the checker uses Python character counts as a practical approximation.

## Indonesian language choices

- Use standard, natural Indonesian unless character voice or story context calls for colloquial speech. Match register consistently across the film.
- Do not use informal abbreviations such as `dgn`, `dsb`, `dst`, `mrk`, `sbg`, `spt`, `thd`, `tsb`, and `ttg`; write the full forms.
- Keep proper names unchanged unless the name has a well-established translation. Preserve diacritics; transliterate unfamiliar characters only when needed for Indonesian readability.
- Keep honorifics and forms of address natural for the source culture and scene. Avoid mechanically copying English address patterns.
- Use standard acronym form without periods (for example, BBC, CIA).
- Use an ellipsis character (`…`) for a pause of two seconds or longer or an abrupt interruption when needed. Do not add ellipses/hyphens merely because one sentence continues over adjacent cues. Do not put a space after an ellipsis when the subtitle begins mid-sentence.
- Avoid splitting a name, noun phrase, or closely related grammatical unit across lines. Prefer breaks at punctuation and natural phrase boundaries; avoid a one- or two-word top line when a better balance is possible.
- Keep terminology, character names, pronouns, and formality consistent. A tiny glossary for names and repeated terms helps.

## Translation checklist

- Translate from the original-language transcript, not from Whisper's English translation output.
- Preserve each cue's ID and timestamps during translation; never hide a timing problem by shifting text arbitrarily.
- Retain plot-relevant details and intent. Condense only when needed for readability, without changing who did what or the tone.
- Mark genuinely unintelligible audio honestly for review; never fill it with a plausible guess.
- Review repeated phrases, puns, names, code-switching, and dialogue under music manually.
- SRT lint cannot tell whether the Indonesian is idiomatic, whether speech is missing, or whether text matches audio; listen and watch.

## Sources

- Netflix Indonesian Timed Text Style Guide: https://partnerhelp.netflixstudios.com/hc/en-us/articles/216009727-Indonesian-Timed-Text-Style-Guide
- Netflix general Timed Text requirements: https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617-Timed-Text-Style-Guide-General-Requirements
- Netflix subtitle timing guidelines: https://partnerhelp.netflixstudios.com/hc/en-us/articles/360051554394-Timed-Text-Style-Guide-Subtitle-Timing-Guidelines
