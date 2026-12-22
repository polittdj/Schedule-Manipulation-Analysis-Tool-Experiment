# B1 notes (builder 1 of 2.8.1: parts A, C, D) — running notes, newest state last
- Base tree for byte comparison: /home/user/wt/a192-base (`git archive 932d0e8e`). Scratch: /tmp/claude-0/s/044530189803/scratchpad/b1/ (bytes.py TREE OUT [stride]; cmp.py A B).
- One predicate `session_payload.is_extended`; one number-decider `extend_record(rec, base)`, called LAST by `build_payload` and by `onepager_actions._payload_from_deck`; `push_applies(st)` says when `push` is written.
- The dark-view grey: Chromium keeps an 8-bit alpha, so white at 4 % is SEEN as 171E28 / 111111 / 0F1A1D. `rgba(212, 212, 212, 0.051)` is seen as 181E29 / 121212 / 101B1D exactly (neutral 206 to 224 all do).
- Pinned `controls` digests hold: 2.8.1's menu-bar moves are undone BY NAME in `item12_split` (`without_grounds`), no digest changed.
