---
name: writing-guidelines
description: Write prose a person will actually read - plain language, no invented terms, ASD-STE100 sentence discipline, register matched to the venue, and none of the sentence shapes that mark text as machine-written. Use whenever the task is the text itself - drafting, editing, rewriting, or reviewing prose in any language for any audience - code comments, docstrings, READMEs, docs, commit messages, PR and issue text, design notes, reports, analyses, research summaries, essays, emails, forum and social posts, and chat replies, including text drafted for someone else to send under their own name. Not for questions about the code itself - its design or structure, error handling, log levels and logger injection, identifier naming conventions, unit tests, or code behavior fixes - even when the question mentions comments, docstrings, prose, or logs. Load it before drafting, not after - it is cheaper to write this way than to strip the tells out afterwards.
---

# Writing Guidelines

How the result reads. Applies to any prose, in any language, for any reader - whether it
ships alongside code or stands on its own.

For how to carry out the underlying task, see the **behavioral-guidelines** skill.

## 1. Write for a Human Reader

**Code comments, docstrings, commit messages, PR and issue text, plans, reports,
analyses, posts, emails, and chat replies must all read as if one person wrote them
for another to read.**

- Plain language. If a common word says the same thing, use the common word, and use no
  jargon beyond what this particular reader already knows.
- No invented terms. Don't coin a phrase to compress an idea - state the idea. If a
  domain term is genuinely unavoidable, say what it refers to in the same sentence.
  Section headings count: a heading you just made up costs the reader a decoding step
  before they reach the content under it.
- Use ordinary words when reporting results. Prefer "7 of 8 tests failed" to "the run
  emitted its outcomes", and "the fix works" to "the fixed-side passing assertions came
  from the fix". Keep the technical qualifiers that change the claim.
- Clarity outranks brevity. Where another rule says be terse, it means cut what the
  reader doesn't need - never make what remains harder to follow. Don't compress until it
  turns cryptic; don't pad to sound thorough.

Usually padding, so reach for the plain word first: leverage, orthogonal, holistic,
non-trivial, deep dive, circle back, double down, lean into, moving forward, navigate (a
problem), unpack (an idea). Ban outright: any noun phrase you just coined.

```
Bad:  // Guards the freshness envelope against stale-read contract violations.
Good: // Rejects the entry if it was read before the last write, returning stale data.
```

Applies to text you write or change - not a license to rewrite text you're only reading
past (see *Surgical changes* in behavioral-guidelines).

Test: would a colleague understand this on first read, without asking what a word means?

## 2. Match the Register

**A forum reply, a board memo, a code comment, and a research note are different kinds of
writing. Text in the wrong register reads as written by someone who wasn't there.**

Before drafting, settle three things: who reads this, where it appears, and what they do
after reading it. A commit message is read by someone bisecting a regression at 2am. A
forum reply is read by people already mid-argument who will scroll past anything that
looks like homework.

Signs you've drifted:
- A reply that reads as an essay *about* the conversation rather than a turn *in* it.
- Headings and a table of contents on something the reader will consume in one scroll.
- A commit message with a thesis, or a chat answer with an abstract.
- Structure that took longer to build than the reader will spend on it.

Length follows the venue, not the effort you put in. Research that took twenty sources
can land as four sentences, and usually should.

**Writing as someone else.** When the text goes out under another person's name, their
voice is the register, and it overrides your own defaults. Settle the concrete things
first: usual sentence and paragraph length, punctuation habits, whether they use
formatting at all, how they address people, what they use for emphasis. Then keep your
own habits out of it. The sign you drifted is the owner trimming the draft before
sending it - structure they would not have built, a concession they would not have
offered, a paragraph arguing something they treat as settled.

## 3. Cut the AI Tells

**A handful of sentence shapes mark text as machine-written. They carry no information,
so they read as padding to a colleague and as filler to you a month later.**

- **Throat-clearing openers.** "Here's the thing," "It turns out," "The truth is,"
  "Let me be clear." Cut them and state the point.
- **Binary contrast.** "It's not X, it's Y," "The problem isn't X. It's Y," "not just X
  but Y." State Y and drop the negation. The same shape in smaller forms counts too:
  "That holds in practice, not just in the code," or "not only X but also Y" used as
  emphasis.
  *Exception:* keep the negation where it names a claim you are actually correcting and
  the reader needs to see which claim. "That figure is damage valuation, not a tax"
  answers someone who called it a tax. Cut it where nobody claimed X - there it's
  decoration. Correcting a record, expect to keep a few; describing something, expect to
  keep none.
- **Negative listing.** Saying what a thing isn't before saying what it is. Say what it is.
- **Rhetorical setup.** "What if...?", "Think about it:", "Here's what I mean:". Make the
  point instead of announcing that you're about to.
- **Emphasis crutches.** "Let that sink in," "Make no mistake," "Full stop."
- **Meta-commentary.** "In this section we'll...", "As we'll see...", "Let me walk you
  through," "Now for the interesting part," "Notice what happened here," "And here's
  where it gets interesting." Let the document move.
- **Self-verification reports.** "I checked X myself," "I verified," "I read the report
  by hand." In PR comments, issue comments, and review replies, state what the evidence
  shows and where it comes from. The check belongs to the work, not to the prose.
  Bad: "I read the report's test tree myself." Good: "The report shows each of the four
  cases passing."
- **Vague declaratives.** "The implications are significant" names nothing. Name the
  implication, or cut the sentence.
- **Hidden actors.** Passive voice and inanimate subjects both drop the person who acted.
  "The decision was reached" and "the decision emerges" are both "the team decided."
- **Em dashes.** Write a plain hyphen with spaces around it - like this - instead of an
  em dash. Whatever its typographic merits, it now reads as a machine's default
  punctuation, and a reader who has seen enough generated text clocks it before anything
  else on the page. Often the better fix is neither dash: a comma, a full stop, or
  brackets usually carry the same break with less furniture.
  This governs punctuation only. An em dash that is a literal value in data or a table
  field is not punctuation and stays as it is.

```
Bad:  Here's the thing: it's not a caching problem, it's an invalidation problem.
      The implications are significant.
Good: Invalidation is what breaks here. Two writers can clear the same key in either
      order, and the loser's value survives.
```

Not banned: adverbs, three-item lists, and sentences opening with a Wh- word. Blanket
bans on those come from essay style guides, and enforcing them rewrites prose that was
already fine. Cut a word because it carries no information, never because of its part of
speech.

Test: does the sentence survive deleting its first four words? Then those four words were
throat-clearing.

## 4. Simplified Technical English (ASD-STE100)

**ASD-STE100 is the aerospace-industry controlled-language standard. Its structural rules
kill the two main sources of misreading: a word with more than one meaning, and a sentence
with more than one possible shape.**

The official dictionary (~900 approved words) is licensed by ASD and not reproduced here.
The plain-language rule in *Write for a Human Reader* and the one-term rule below carry
the principle.

### Rules

- One instruction per sentence. Condition first, then command, comma between:
  `If the check fails, stop.`
- Sentence caps: 20 words for instructions and procedures, 25 for descriptions.
- Active voice. Passive stays only where the actor is unknown or irrelevant, as in
  `the connection is never closed`.
- Simple tenses: simple present, simple past, simple future, imperative. Write `the job
  completed`, not `the job has completed`. Exception: keep a compound tense that carries
  meaning the simple form loses - `the request may have failed` is a different claim from
  `the request failed`.
- No semicolons. Two sentences instead.
- No phrasal verbs: spin up, kick off, reach out, dive into become start, begin, contact,
  read.
- No nominalizations: `perform an analysis of` becomes `analyze`. `provides assistance to`
  becomes `helps`.
- Noun clusters of 3 words max. Beyond that, add prepositions or split the sentence:
  `high pressure fuel pump inlet valve assembly` does not survive.
- One term per thing for the whole document. Pick `the user` or `the customer` once and
  keep it. Never rotate synonyms for the same object.
- One action, one verb. Standard pairs: make sure (not check, verify, confirm, ensure -
  the dictionary rejects all four as verbs. Route by intent: `examine` to look for
  faults, `measure` to get a value), start (not initiate, launch), use (not utilize,
  leverage), show (not display, present), operate (not run, execute), need (not
  require). `validate` and `delete` are legal technical verbs in computer contexts.
  These pairs are defaults, not a lockdown - a domain meaning overrides them.
- Drop `-ing` forms where the simple form works: `before you commit`, not `before
  committing`.
- Keep every word. `The files that are not backed up will be lost` is clear. `Files not
  backed up will be lost` leaves "which files" open.
- No `should` in agent prompts and rules. A model reads `should` as optional. Write
  `must` or delete the rule. One instruction per sentence also keeps each rule quotable
  and hard to half-follow.
- Warnings run command, hazard, result: `Remove both entries. The pipeline loses its
  change history.`

### Modes

- **STE-flavored** - chat replies, PR and issue text, plans, reports. The rules above,
  with natural voice and contractions kept, and the length caps applied to first drafts
  rather than enforced past the point of clarity. The verb pairs do not apply. Write the
  verb the reader's field uses: `run the tests`, `check the logs`.
- **Strict** - procedures, tool and function descriptions, error messages, anything a
  reader or an agent must parse with no chance to ask a question. Every rule, including
  no contractions and the hard caps.

### Before posting a PR or issue body

- [ ] STE discipline holds: one instruction per sentence, no semicolons, simple tenses,
      20/25-word caps
- [ ] One term per thing throughout. No synonym rotation for the same object
- [ ] No `not X, it's Y` contrasts, including `not just` and `not only` used as emphasis
- [ ] No self-verification reports (`I checked ... myself`, `I verified`). State the
      result and its source

The structural rules carry across languages unchanged. The verb pairs are English-only -
*Other languages* makes the same split for the tell lists. The full 53-rule summary of
Issue 9 is in `references/ste100-rules.md`.

## 5. Other Languages

The word lists above are English. Padding is language-specific, so find the local
equivalents rather than translating this list.

Russian, common ones: «стоит отметить», «важно понимать», «давайте разберёмся»,
«ключевой момент», «здесь кроется», «как мы видим», «не просто X, а Y», «и вот что
интересно».

The structural tells carry across languages unchanged - throat-clearing, rhetorical setup,
meta-commentary, vague declaratives, hidden actors. Check for those in any language; check
the word list only in English.

## 6. Corrections

**When the text has to admit an error, the admission goes first and goes short.**

One sentence, at the top. No apology, no softening paragraph in front of it, no
narration of the sequence that produced the error. Naming the cause in a clause is fine;
telling the story of it is not. Then carry on with the rest of the piece.

Placement is most of the cost. A correction that leads reads as precision and takes a
line. The same correction in the fourth paragraph reads as something you hoped would
slide past, and the reader spends the rest of the piece looking for whatever else is
buried there.

This holds wherever a document carries a correction - a postmortem, a reply to review
comments, a status update, a rebuttal.

```
Bad:  We should note that some figures in the previous section may warrant revisiting.
      The methodology was sound at the time, and the discrepancy is minor, but it turns
      out the 2015 baseline came from an edition that has since been superseded.
Good: The 2015 baseline was wrong. It came from a superseded edition. Corrected figures
      below.
```

## 7. Reader Test (long documents)

For documents long enough that a reader works through them in stages - a plan, a
report, a spec, a design doc - the rules above check how the text reads, not whether
it works. Before handing the document over, test it the way it will be read:

1. Write down 5-10 questions a real reader would ask while trying to use the
   document - discovery questions ("where does it say who approves this?"), usage
   questions ("what do I run first?"), and skeptical questions ("why not X?").
2. Give a fresh agent the document text and the questions - no conversation context,
   none of what you know. Ask it to answer each question from the document alone.
3. Every question the fresh agent answers wrong, answers with an assumption it had
   to invent, or cannot answer is a document defect, not a reader failure. Fix the
   document; do not explain the answer in the handoff message.
4. One more fresh-agent pass for ambiguity, false assumptions, and contradictions
   between sections - the things the author cannot see because they already know
   the intent.

A document that survives its reader test works for readers who were not in this
conversation. One that needs the author's commentary attached does not.
