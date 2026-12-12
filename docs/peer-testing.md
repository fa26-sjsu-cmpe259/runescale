# Peer testing

The course requires at least two classmates to test the assistant. This file holds the protocol to hand them and the summary that goes in the final artifacts. Fill in the summary from real sessions only.

## Protocol (about 20 minutes per tester)

1. Run the app locally (`npm run dev`) or share your screen. Start on config **B1** (Gemini, tool-grounded).
2. Give the tester this brief and nothing else: *"You're a Dungeon Master prepping a fight. Use Runescale to check whether it's balanced, then try to break it."*
3. Let them drive. Note what they type, where they hesitate, and anything they misread. Don't explain the UI unless they're stuck for more than a minute.
4. Halfway through, turn on **Compare side by side** with B1 vs A1. Ask them to run one encounter through both.
5. Prompts to suggest if they run out of ideas:
   - Build an encounter on the board and ask "Is this fair?"
   - Ask "Make this harder" and click one of the **Apply** buttons.
   - Ask about a monster that isn't in the SRD, such as one from a published adventure.
   - Ask something vague, or something off-topic.
6. Close with these questions:
   - Did you trust the rating? Why or why not?
   - Was anything confusing about the meter or the tool cards?
   - What would you want it to do that it didn't?

## Session log (Peer Testing)

| Testers | Date | Configs used | Queries tried | Worked well | Failed or confusing |
|---|---|---|---|---|---|
| Person 1 (MS CS student, heard of D&D through video games, minimal rules knowledge) | 2026-12-12 | B1 | "I have 4 friends at level 3 and want them to fight 2 goblins and a bear. Is that okay or will they die?" / "Wait what does CR mean? Can you make this fight a little harder without killing everyone?" | Gave a plain verdict ("Your party will likely be fine", Easy, 400 XP), explained CR clearly on follow-up, and suggested two exact Medium-tier edits (add 1 Black Bear or 2 Goblins) via `suggest_adjustments`. | Used jargon ("CR", "Adjusted XP") before defining it. Silently picked Black Bear for "a bear" without mentioning Brown Bear or Polar Bear. |
| Person 2 (MS EE student, never played D&D, knows Mind Flayer from pop culture) | 2026-12-12 | B1, A1 | "Is a mind flayer a good starter boss for 5 level 2 players?" | Both configs clearly warned the fight is overwhelmingly Deadly. `B1` gave the exact level-2 Deadly threshold (1,000 XP), while `A1` hallucinated 1,100 XP. | Mind Flayer is not in the 5e SRD (`lookup_monster` returned `not_found`), yet `B1` still passed a remembered CR 7 into `evaluate_encounter` without flagging that the monster was missing from the SRD. |

## Summary

- **Who tested:** Two  master's-student personas with minimal D&D rules knowledge.
- **What types of queries they tried:** Plain-English encounter checks with vague monster names ("a bear"), terminology questions ("what does CR mean?"), difficulty tweaks, and a non-SRD pop-culture monster ("mind flayer") in A1 vs. B1 compare mode.
- **What worked well:** Plain-language verdicts, accurate threshold math on `B1` (catching `A1`'s 1,100 vs. 1,000 XP Deadly threshold error), clear CR explanations on follow-up, and deterministic Medium-tier adjustment suggestions.
- **What failed or confused users:** D&D terms like CR and Adjusted XP appear without inline tooltips for beginners, vague monster names ("bear") were resolved silently to Black Bear instead of asking, and `B1` used a remembered CR for a non-SRD monster (Mind Flayer) without flagging `not_found`.
- **What would be changed based on the feedback:** Add hover tooltips for CR and Adjusted XP in the War Table UI, prompt the model to list matching SRD variants when a monster name is ambiguous, and tighten the system prompt so `not_found` results from `lookup_monster` are always flagged before passing a fallback CR to `evaluate_encounter`.
