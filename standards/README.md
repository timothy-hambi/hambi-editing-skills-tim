# Standards

House rules that apply to every HP edit unless the ticket or Brand Hub says otherwise.

- `editing-standards.md` holds the main rulebook: captions, B-roll, pacing, hooks, colour, audio, CTA and compliance, plus the pre-export checklist.
- `ugc-standards.md` holds the UGC (creator ad) rules: native caption and overlay style, picture/VO sync, audio gaps and review cards. It overrides `editing-standards.md` on UGC edits.
- `CHANGELOG.md` holds the dated history of both files. The editing skills don't read it, so the rule files stay short.

Every rule has an ID (C1, B4, P2, UC1 and so on) so feedback and QA notes can reference it directly, for example "see S5".

## How the files grow

- Feedback that applies across clients (e.g. "don't cut mid-sentence") becomes a new numbered rule in the right section of `editing-standards.md`, or of `ugc-standards.md` if it's UGC-only.
- Feedback for one client (fonts, colours, offers, pronunciation, banned visuals) goes in that client's file in `brand-hubs/`, or the Client overrides appendix in `editing-standards.md` if the client has no file yet. Never in sections 1–8.
- Feedback for one ad (swap this clip, change this word) stays on the ticket.
- If it's unclear whether a rule is general, propose it to Tim before adding it.

When you add or change a rule: give it the next number in its section, bump `version` and `updated` in the file's header, and add a dated line to `CHANGELOG.md`. Don't put dates or "(Added …)" notes in the rule itself.

Sign-off words, finding these files and the note-sorting step the editing skills follow live in the hambi-editor plugin: `plugins/hambi-editor/skills/hambi-editor/references/shared-rules.md`.
