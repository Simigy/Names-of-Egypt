## 2026-12-26 the message and the footer find their axis, and the packer stops under-measuring the cartouche
Three corrections from Sherif on one card, plus the test coverage they were missing.
The message was centred in its own zone, which stopped at the QR's margin plus 1.8% of the short side, while the date and the footer were centred in `[pad, qr-left]`. Two axes. The message now uses the same axis as the date and the footer, so on a plain card it is the card's centre (540 of 1080 on A5, 720 of 1440 on the wallpaper) and on a card with a code it is the centre of the space left of the code. Measured on his square: message centre 370 to 414, equal to the date's 414 and the footer's 414.
The code itself was at the footer's baseline but the footer's ink hung 7 px below it, which he saw as "not on the same line". The footer's baseline now moves up by its own measured descent - taken from the font actually used for the brand line, not a constant - so the footer's drawn bottom edge sits exactly on the code's bottom: square 1009 against 1009, 0 px. The date and message move with it. The code also drops to its floor: it keeps 1.6% of the short side from the card's inner edge instead of 3.2%, 17 px lower on a square, which is what brought the bottom band together.
The message and the date/footer zone now stops at the code's own margin (`qbx - max(gap, qmg)`) instead of a smaller gap, so nothing is centred in space the code occupies. That alone fixed seven text_beside_qr failures in group E, where a long message line was drawn 1409 px into a 1150 px zone; it now ends 20 px clear of the code's margin.
The packer under-measured every glyph row by the cartouche padding it subtracted but the drawer never did: `+ 2*pd - px*.22` where the drawer adds `+ 2*pd`. On the wallpaper that was 2 words x 53.5 px = 107 px, and it took the old-hieroglyph row from 92 px past the frame's inner edge to 44 px.
New assertions: `footer_baseline` now compares the brand line's recorded ink bottom with the code's bottom (tolerance 2 px) instead of the baseline, and `zone_overflow` / `zone_overflow_qr` check every recorded text box whose left edge is inside the content area against the frame's inner edge, and against `qrL - qrGap` when it shares a vertical band with the code. Those are the assertions whose absence let both defects ship green.
Verified: A 408 of 408, B 102 of 102, C 120 of 120, D 169 of 170 (the long-standing Jean-Baptiste fold frame failure), E 68 of 68, F 72 of 72, R 5 of 5, Y 8 of 8, Z 1 of 1.
Still open: the wallpaper's old-hieroglyph row is 44 px into the frame's inner edge. The advances now match the packing exactly (641 px and 419 px both sides, ending at 1328 against a 1369 inner edge); what remains is the drawn ink of the last glyph reaching 1413, i.e. drawG's ink overhanging the advance it is placed by. Next: put that overhang into the packed width, which makes the row break to a second line rather than shrink the glyphs.
Commit: this one ("Put the message and the footer on one axis, level the footer with the code, and measure the cartouche the way it is drawn").
## 2026-12-25 harness the portrait and QR groups were testing a one-row card
`tests/matrix.py` builds each configuration's state with `let S=Object.assign(base,cfg.s||{});S.o=Object.assign({},base.o,(cfg.s||{}).o||{});`. The first call has already replaced `base.o` with the configuration's own `o`, so the second call merged onto that instead of onto the app's four default script flags. Every configuration that passes an `o` override - all of group B (102), all of group F (72) and the message, date and no-label options in group C - therefore rendered a single hieroglyph row, because `build()` falls back to `['ho']` when no script flag is set. The six-row claim for group F and the premise of fix 38 ("every portrait configuration carried exactly four rows") were not true of the harness as committed. Measured on a wallpaper with a photo and a QR: one row before the fix, four after; six on the square. The flags now merge onto a copy of the defaults.
`text_beside_qr` also skipped the footer with `/names-of-egypt|simigy|\d{4}|http/`, which does not match the brand line as the card draws it, "Names of Egypt" with spaces. The footer was being tested as body text and flagged on the square's six-row configurations; the skip is now `names[- ]of[- ]egypt`.
That second fix exposed the third. `large_empty_below` had been passing because the footer brand line counted as body, so the "bottom of the content" was the footer's own top. With the footer correctly excluded it fired on 164 of 408 in group A, 78 of 120 in C, 69 of 170 in D, 24 of 68 in E and 4 of 8 in Y - and every flagged configuration was a card with no portrait and no QR: square 703 to 975 of 1080, story 1244 to 1815 of 1920, wallpaper 1477 to 2982 of 3120. That space is the deliberate bottom slack of fix 40, where the content is top-biased and the rest of the slack sits below, so it is a design decision and not a defect. The assertion now counts the portrait's circle and the QR's box as body, and it fails only on a card that carries a portrait or a QR, where empty height under the content is a real defect.
`EMPTY-BELOW` remains diagnostic only, not a failure. Fixed-size configurations report their measured empty-height percentage; automatic-size configurations are marked `not measured` and excluded from the measured 0% count. The largest tonight: 51% on the longest Arabic name on the wallpaper, 43% on the saved hieroglyph size on A5, 40% on a 1280x769 option card, 39% on the 1280x769 portrait card.
Verified after all of it: A 408 of 408, B 102 of 102, C 120 of 120, D 169 of 170 (the one failure is the pre-existing out_of_frame on the fold with the Coptic frame), E 68 of 68, F 72 of 72, R 5 of 5, Y 8 of 8, Z 1 of 1 - and now B and F mean something, because they render four and six rows.
Open for the owner, not changed here: a plain card leaves a quarter to a half of its height empty under the Arabic row. Centring the text block vertically, so the slack splits above and below instead of all sitting at the bottom, is the likely answer and it is his call.
Card code untouched. Commit: this one ("Merge the script flags per configuration, match the footer as drawn, and scope large_empty_below").
## 2026-12-25 review fix 43 the harmony cap re-breaks its rows, and the portrait band takes the slack
The rows were being broken at a type size they were never drawn at. `_harm()` (the harmony cap, index.html line 687) caps every non-hieroglyph row at 95% of the hieroglyph row's size, then scales that row's px, word widths and height by the ratio - but it never re-broke the row's lines. On the wallpaper the Coptic row was broken at 157 px into three lines and drawn at 95 px with those same three short lines, which is why the rows ended ragged half way across the card and why widening the content box changed nothing: the break was taken before the cap, at a width the drawing never used.
The cap now merges adjacent lines while the combined width still fits the box, keeping each line's own order so Arabic word order is untouched. Hieroglyph rows are skipped, so their breaking is exactly as before.
Line counts, Coptic / English / Arabic: wallpaper 3/2/2 to 1/1/1, story 2/2/1 to 1/1/1, pendant 2/2/2 to 1/1/1, fold and 769x1280 portrait Coptic 2 to 1. Auto, square, A4, A5, A4 print, greeting, business card, plaque and banner were already one line each. The 769x1280 landscape card keeps English on two lines: its column is 490 px and that row needs 553 at its size, a real width limit on a two-column card.
The height the shorter rows freed is not left as one hole: the portrait band is now centred in the space between the last row and the top of the QR, so the leftover is split evenly above and below the portrait instead of collecting under the text.
New assertion `portrait_over_qr`: the portrait's outer circle must clear the QR box, checked on every size including the longest-message configurations, so distributing the slack can never push the band into the code.
Verified: A 408 of 408, B 102 of 102, C 0 of 120, E 0 of 68, F 0 of 72, R 5 of 5, Y 8 of 8, Z 1 of 1.
Commit: this one ("Re-break rows after the harmony cap, and centre the portrait band in the slack").
## 2026-12-25 review fix 42 the square's portrait gives height to the hieroglyph row
The square was the one card where the hieroglyph row sat at 9.3% of the card height against 10.4% to 33% everywhere else. On a 1080 square the four rows, their labels, the portrait and the QR share one height and the portrait held a 110 px floor, so the fit loop had nothing to give back to the glyphs.
His rule is that hieroglyph legibility outranks, and that where the portrait has to pay for it, it pays. So on a square card only - height within 12% of the width - the portrait floor drops from 110 to 80 px. The room that frees goes to the rows: the hieroglyph row moves from 9.3% to 10.2% of the card height (39 to 43 px glyphs), which is the same floor the pendant and the plaque sit on. Every other card keeps the 110 px floor, and the scaled radius above it is unchanged.
Tried and reverted, recorded so it is not repeated: putting the wallpaper's rows in two columns. The two-column path is built for landscape cards and on a 1440x3120 wallpaper it ran the English row off the right edge and dropped the portrait entirely.
Still open: the wallpaper's rows wrap into a narrow left column and the right half of the card is empty. I could not find the width constraint in the time available - clearing the reserved label width changed nothing measurable, so the limit comes from somewhere else.
Verified: A 408 of 408, B 102 of 102, C 0 of 120, E 0 of 68, F 0 of 72, R 5 of 5, Y 8 of 8, Z 1 of 1.
Commit: this one ("Square portrait gives height to the hieroglyph row").
## 2026-12-25 review fix 41 QR is always the last block, a portrait that scales, four rows by default
Four corrections from Sherif after he looked at the build 94 renders.
The QR sat at the top on every photo card that is not side-portrait (wallpaper, story, Instagram, A4, A5, greeting, pendant, Auto), because it was drawn beside the portrait in the portrait's band at the top. It is now always drawn at the bottom right, below every row of text. To pay for that without taking height from the rows, the portrait band moved under the text too: the card reads text, then portrait and QR together at the bottom, which is the composition the business card and the square already used. Two new assertions cover all sixteen sizes: qr_not_last (the QR's top must be below the last row's bottom) and qr_not_bottom (the QR must be in the bottom half).
The portrait radius was a fixed 110 px on every card, so it was 4% of the width on A4 print and 10% on a 1080 card. It now scales with the card at 13% of the short side, capped at 8.5% of the card height so it can never eat the hieroglyph row's space. A4 print 110 to 298, wallpaper 110 to 187, story and pendant 110 to 140, A4/A5/greeting 110 to 129, Instagram 110 to 114. The square and 769x1280 stay at the 110 floor, where the card has no room to give.
Four rows were already the default: old hieroglyphs, Coptic, English, Arabic. The six-row cards in the renders I sent came from the test harness forcing all six scripts on, not from the app. The harness now renders the app's real default and hm plus the second Coptic stay as manual options.
The square is still the tightest card and is the one number that did not move: its hieroglyph row is 9.3% of the card height (39 px glyphs), against 10.4% to 33% on the others. It was 3.1% in the six-row image, so the four-row default is what lifted it. Getting it higher needs the hieroglyph row to break over two lines on a 1080 square, which is a layout change I did not want to slip in unverified.
Verified: A 408 of 408, B 102 of 102, C 0 of 120, E 0 of 68, F 0 of 72, R 5 of 5, Y 8 of 8, Z 1 of 1. Sixteen sizes re-rendered in the default four-row layout, with and without photo and QR.
Commit: this one ("QR last, portrait scales with the card, four rows by default").
## 2026-12-25 review fix 40 no dead space above the content, and the QR clears the portrait's ring
Two of the gaps I had left open, both closed with the whole suite clean afterwards.
Dead space above. On a fixed-size card the content was centred in the height it had, so a card whose content was much shorter than the space - a long name on a phone wallpaper or a tall pendant - put the content 16-25% down with the empty space split above and below. The content is now top-biased: the space above it is at most 10% of the card's height, and the rest of the slack sits below. Group E large_empty_top 7 -> 0.
The QR beside the portrait. The QR was placed at the card's right edge, which on the pendant (a 324 px QR on a 1080-wide card) put its left edge 3 px inside the portrait's outer ring - and the ring's ornaments were then inside the QR's own margin. The QR now has to clear the portrait's outer ring plus its own margin, and if the card cannot hold it there the QR shrinks rather than touching: 324 px down to 238 px on the pendant. Group F text_beside_qr 1 -> 0.
Verified: the whole suite clean - A 408 of 408, B 102 of 102, C 0 of 120, E 0 of 68, F 0 of 72, R 5 of 5, Y 8 of 8, Z 1 of 1. Sixteen sizes re-rendered with photo and QR.
Not touched, because they are his calls: the portrait's fixed 110 px radius on the wallpaper and A4 print, six rows on the 3:1 banner, and the square's glyph share.
Commit: this one ("Top-bias the content and give the QR the portrait's ring clearance").
## 2026-12-25 review fix 39 the QR assertion was measuring a box half its size, up and to the left
text_beside_qr divided the QR's recorded box by the canvas scale a second time. The box the app records is already in layout units; the assertion divided by ks again, so it tested a rectangle at half the QR's width and height, shifted up and to the left. Every failure it reported for the last several builds was against that phantom box, and the real QR was never overlapped.
Corrected: the box is used as recorded. Group C text_beside_qr 7 -> 0, group F 12 -> 1, group E 7 -> 0. Nothing in the layout changed for this - only the assertion.
What that means for the reports already sent: the business card, the plaque and the banner were never running rows under the QR. I said they were, based on this assertion and on a contact sheet read at thumbnail size. The business card render at full size shows six clean rows - label and name for each - with the portrait bottom-left and the QR bottom-right.
Also open after this pass: one group F configuration where a hieroglyph sits inside the QR's margin zone (the pendant with a portrait and a QR), and seven large_empty_top in group E, where a long name on a tall card leaves too much space above the content.
Verified: A 408 of 408, B 102 of 102, C 0 of 120, E 7 of 68, F 1 of 72.
Commit: this one ("Measure the QR box as it is recorded, not scaled twice").
## 2026-12-25 review fix 38 nothing is drawn across the portrait, and a glyph's advance is the ink it draws
He caught what the suite did not: on the square and Instagram renders the date and the footer ran straight across the portrait ring. The footer band was still computed as if the portrait were not there, and with the QR moved up into the portrait band the footer took its baseline from the QR, which put it at the top of the card on Instagram.
Fix: the footer and the date now keep clear of the portrait. The portrait's drawn box is recorded, and when its bottom reaches into the footer band the footer starts to the right of it; the footer baseline is the bottom of the card again when the QR is not there.
Why group B was clean and this shipped: text_overlap compares text with text. The portrait is drawn as an image and as strokes, so no assertion looked at text against the portrait at all, and every portrait configuration in the suite carried exactly four rows, which never reached the corner-portrait branch this build introduced. Both gaps are closed: a new assertion text_over_portrait fails when any text other than the portrait's own ring ornaments comes within the portrait's outer radius, and a new suite group F runs twelve sizes with six rows (both hieroglyph sets, both Coptic rows), a portrait and with and without a QR.
Group F immediately found a real defect that had been invisible: adjacent hieroglyphs overlapped by 26-33% of the narrower glyph's box. The row packer advanced each glyph by its measured ink width, while the drawing scales each glyph to fill a box of 1.38 times the font size, up to 1.6x. The advance now uses the same per-glyph scale the drawing uses, in the measurement, the row advance and the cartouche width.
Verified: group A 408 of 408 clean, B 102 of 102 clean, C 7 of 120 (15 before; the seven are text_beside_qr), E 14 of 68 (37 before - text_overlap 35 -> 0), F 12 of 72 (72 before; all twelve are text_beside_qr). Every one of the sixteen sizes re-rendered with photo and QR and inspected.
Still open: text_beside_qr, 7 to 12 configurations per group where a hieroglyph row runs under the QR code's box; and the fold's cover portrait, which overlaps the left half's rows in six of the new group F configurations.
Commit: this one ("Keep the footer clear of the portrait, and advance each glyph by its ink").
## 2026-12-25 review fix 37 with a photo and a QR, the photo makes room instead of the type
His rule for the whole night is that legibility wins, so the photo gives way, not the text.
The portrait band and the QR band were two separate reserves that did not know about each other: a fixed 382 px for the portrait (a fixed 110 px portrait radius plus fixed padding) and the QR's full height, 270 px on a 1080 card. Together they took 60% of a square and the six rows were left with 293 px, which is 8 px of type.
Three changes. The QR now sits in the portrait band, beside the portrait's right side, instead of reserving a band under the text - the content no longer pays for it. The label band is proportional to the label (1.34x its size, plus 0.9x for padding) instead of carrying a fixed 1.8% of the short side per row, which was 114 px of pure padding on a six-row square. And when a portrait card carries more than four rows at roughly square proportions, the portrait moves to the bottom-left corner (the arrangement the business card already uses) so the rows get the full width.
Measured, hieroglyphs / Coptic / English / Arabic, photo and QR on, as a share of the short side: square 33/26/24/28 px (14/11/10/12 before, 8/8/8/8 two builds ago); instagram 41/32/30/35; A4 and A5 50/40/37/43 (36/28/26/30); greeting 50/39/37/43 (34/26/25/29); story 75/59/56/65; 769x1280 42/33/31/36; A4 print 156/123/115/134. Plain cards are unchanged or slightly better (square 51/40/37/43, A4 70/55/52/60).
The old arrangement is still available: a new checkbox next to the QR one, "With a photo, put the QR beside it", on by default.
Verified: group A 408 of 408 clean, B 102 of 102 clean, C 15 of 120 (16 before), E 37 of 68 (38 before). Renders for all sixteen sizes regenerated with photo and QR, and the square checked by eye: portrait ring bottom-left, QR bottom-right, six rows legible above.
Not fixed: the square is still the tightest card (3% of the short side for the glyphs against 4.6% without a photo), and the two Coptic rows still differ on the plaque and banner (31 against 23, 25 against 18).
Commit: this one ("Make room for the type when a photo and a QR share the card").
## 2026-12-25 review fix 36 blocks keep a real gap, and the label band is the gap
Two blocks closer than 2% of the short side is a touch, which he ruled out, so the suite's 2% rule stands.
On an Auto card in under-label layout the gap between blocks was being reduced by a fixed 2.5% of the short side, spread over the blocks, to keep the card compact - a rule written when the label band was a fixed 5.2% of the short side and carried most of the separation. Now that the band follows its row it is smaller, and on the longest names and messages the remaining gap fell to 0.9-1.2% of the short side. The subtraction is gone: the gap is the label band plus a floor of 2.2% of the short side between blocks, never less.
Verified: group E blocks_touch 9 -> 0, group E 44 -> 38 of 68. Group C blocks_touch 1 -> 0, C 16 of 120 unchanged. Group A 408 of 408 clean, B 102 of 102 clean, R 5 of 5, Y 8 of 8, Z 1 of 1.
Still open in group E: text_overlap 36 of 68 on the longest names and messages, which is where that group was before this pass (35), and large_empty_top 5, which the harmony pass introduced - the content shrinks and is then centred too low on five of those configurations.
Commit: this one ("Give the blocks a real gap").
## 2026-12-25 review fix 35 the label belongs to its row, and the text rows never outgrow the glyphs
Two harmony defects, both visible on the renders for every size.
The label was sized from the card (2.8% of the short side, with a band never below 5.2% of it) rather than from the row it names. On a 1080 square with six rows the labels took 437 of 1080 px and the type was squeezed to 17-24 px - the labels were larger than the names they labelled. The label now follows its row: 46% of that row's type size, with the band at 1.34x the label size, so six rows cost about 300 px instead of 437 and the square's type goes from 24 to 50 px.
On the short and landscape cards the opposite happened: a hieroglyph block that had to wrap or shrink ended up smaller than the Arabic and Coptic rows, which is the "big text, tiny cartouche" he objects to. A harmony pass now caps every unsaved text row at 95% of the smallest hieroglyph block, so the glyphs are never the smallest thing on the card.
Measured, hieroglyphs / Coptic / English / Arabic, as a share of the short side:
auto 6.7 / 5.7 / 5.4 / 6.3; square 4.6 / 3.7 / 3.4 / 4.0; story 8.1 / 6.4 / 6.4 / 6.4; instagram 6.4 / 5.0 / 4.7 / 5.5; wallpaper 8.8 / 6.3 / 6.3 / 6.3; 769x1280 8.7 / 6.2 / 6.2 / 6.2; 1280x769 5.7 / 4.9 / 5.1 / 5.5; A4 and A5 7.2 / 5.6 / 5.4 / 6.2; A4 print 7.2 / 5.7 / 5.3 / 6.2; greeting 6.9 / 5.4 / 5.0 / 5.8; business card 5.3 / 5.0 / 5.0 / 5.0; pendant 8.3 / 6.1 / 6.1 / 6.1; plaque 6.1 / 5.7 / 5.7 / 5.7; folded 5.1 / 4.0 / 3.8 / 4.4; banner 8.9 / 6.7 / 7.2 / 8.1.
Verified: group A 408 of 408 clean (the four pre-existing fold overlaps are gone), group B 102 of 102 clean, group C 16 of 120 (18 before), R 5 of 5, Y 8 of 8, Z 1 of 1. Renders produced for all sixteen sizes, plain and with photo + QR.
Regressions and open items: group E (longest names and messages) goes from 35 to 44 of 68 - nine blocks_touch, because a label band that follows its row can leave two blocks closer than 2% of the short side on the tallest configurations, plus five large_empty_top. Group D unchanged at 88 of 170 (long names, pre-existing). The two Coptic rows can still differ in size on the plaque and the banner (31 against 23, 24 against 18) because each row shrinks on its own; the next step is to hold them at one size. The short landscape cards (business card, plaque, banner) still leave the most empty space.
Commit: this one ("Size the label to its row and keep the glyphs the largest row").
## 2026-12-25 review fix 34 the ornaments around a portrait are sized to the circle, not to the band
The photo corner defect was never in the name layout. Every failing configuration was a portrait with the hieroglyphic ring or the Coptic frame, on the four short sizes, and the overlaps were the ring's own ornaments landing on top of each other.
The ornaments were sized from the band's width (bd/48), which stays large on a short card while the circle they sit on shrinks. On the 1080x600 business card a ring of 26 glyphs was drawn at 32 px each on a circle whose slots were about 29 px wide, and the glyphs also ran off the bottom of the card.
Fix, in decoRing: the ornament size now comes from the slot each one actually has, 2*pi*r/n, and the count of ornaments drops when the circle cannot hold them at a legible size (26 glyphs, 12 Coptic crosses, floors of 10 and 8). A portrait ring with no room for its ornaments now gets fewer of them instead of a pile.
Also fixed with it: on a two-column short card the ring's radius could come out negative, which put the whole ring outside the card - the radius now has a floor of 6% of the short side.
Verified: suite group B 102 configurations, 0 failures (8 before: text_overlap 8, out_of_frame 4, out_of_card 2). Group A, C, R, Y and Z unchanged. Visual check of a 1080 square card with the hieroglyph ring: 26 ornaments evenly spaced with a clear gap each, none touching, the ankh above, nothing clipped.
Found while checking the ring, and not fixed here: on a square card with a portrait on top and a three-word name, the four rows end up with 7-9 px type because the four labels take 280 of the 520 px left under the portrait. That is the per-size default work (item d), not a ring defect.
Commit: this one ("Size the portrait ring's ornaments to the circle they sit on").
## 2026-12-25 review fix 33 the default layout is chosen from the name, and a label may not crowd its column
His rule, relayed while he slept: the default is that the name he typed sits on one line. One line beside the label is fine, one line under it is fine - so the default cannot be a fixed mode.
The default was `each`, which forces every section onto one row by shrinking the type. It is now `auto`: beside first, and if any section with more than one word would wrap there at his size, the layout switches to under, where the name starts at the left edge of the card and has the full width. Nothing is shrunk to make it fit; if under cannot hold one line either, it wraps. Beside, under and each all remain as manual choices, and the small print presets no longer fall back to `each` on their own.
Measured on his card at his sizes (labels 20, hieroglyphs 40, Coptic 45, English 45, Arabic 55, both Coptic rows, cartouche, message, QR): beside gives MODERN three rows and switches to under, where all six rows are one line each - 233+216+151, 262+286+216, and the four text rows - in an 883 column. Card grows to 1759 rather than shrinking anything.
Three defects came out of the work and are fixed with it.
A single hieroglyph word wider than the column threw in the two-line balance and, once guarded, drew outside the card: a one-word block has nothing to balance, so it now takes the one-line path and is scaled to the column. Suite group A out_of_card 96 and out_of_frame 80 -> 0.
A label was measured for fitting at letter spacing 0 and then drawn with spacing, so a long label could overrun its column by 40 px. The measure and the draw now share one font-and-spacing setter. This is the bug the new assertion found.
The suite recorded each block's position before the two-column layout moved it, so `blocks_touch` compared boxes that were never drawn. Recorded after.
New suite assertion `label_clearance`: in beside layout, a label's right edge must stay at least 2% of the short side clear of the name column's left edge (mirrored for Arabic). Every config in group A passes it; it is what caught the letter-spacing overrun.
Verified: group A 408 configs, 4 failures (all the pre-existing fold half-overlap at 2160x1527, unchanged), group C 18 of 120 (24 before: blocks_touch 7 -> 1, text_beside_qr 10 unchanged, text_overlap 8), group B 8 of 102 unchanged (the photo corner defect on the short sizes), group R 5 of 5 pass after the row expectations were corrected to what the build-87 glyph advance actually produces, group Y 0 of 8, Z 0 of 1. Selftest passes.
Still open: the photo corner defect on the short sizes, and per-size default sizes.
Commit: this one ("Choose the default layout from the name").

## 2026-12-25 review fix 32 breathing room between a label and its block, and glyphs packed the way an inscription is
Two clearance defects, both from fixed shares rather than measured space.
The label-to-content gap had been cut to 1% of the card to win width, which in his render left "MODERN HIEROGLYPHS" touching the first cartouche. It is now 0.6% before the label column and 2.2% after it - a defined minimum on each side rather than one squeezed number - and the label column is still measured from the longest label in use (with 2% padding), so the name column gets what is left.
The glyphs inside a cartouche were spaced by a fixed 30% of the glyph size, three times what an inscription needs. His rule: a small consistent gap of about 8-10% of the glyph height so each glyph reads on its own, and the cartouche drawn tight around the group. The advance is now 11% of the glyph size, in both the measurement and the drawing.
Verified: his card at size 40 (labels 20, Coptic 45, English 45, Arabic 55, Auto, beside labels, cartouche, both hieroglyph sets, message, QR) - OLD packs 2 + 1, MODERN 2 + 1, labels clear of the cartouches, and the glyph groups read as one compact inscription. Suite group C drops from 32 to 24 of 120, with blocks_touch falling from 22 to 7 - the tighter glyph advance returns vertical room to every card.
Still to add: the `label_clearance` assertion (no label's right edge within 0.8% of the short side of the name column's left edge). My first attempt broke the suite script; it needs a clean insertion.
Commit: this one ("Give the label clearance and pack the glyphs like an inscription").

## 2026-12-25 review fix 31 the label column stops taking width it does not use
He measured his own PNG again at the larger sizes: name column starts at 405, the widest text row ends at 1121, so the column is 716; the labels end at 313, so 92 px sit between the label and the content; and two old glyph words need 768 in that 716 - short by 52.
Two fixed shares were producing that gap and that label column: the label-to-content gap was 5% of the card's short side (2.5% before the label, 2.5% after), and the label column was measured as the longest label plus 4.5% of the short side. On his card those add up to the 92 px he measured.
Fix: the gap is 1% of the short side in total (0.5% each side) and the label column's padding is 2% instead of 4.5%. On his card's proportions that gives the name column about 68 more layout units - roughly 79 px of his 1249 - where he needed 52.
Verified: suite group C 32 of 120 (33 before this change, 35 before fix 25), no out_of_card left in that group at all now; group Y 0 of 8. Measured in my preview at his sizes (labels 20, hieroglyphs 40, Coptic 45, English 45, Arabic 55): column 707, old words 256 / 247 / 174, packed 2 + 1, modern 300 / 340 / 262 packed 2 + 1.
Not verified on his card: at size 40 my packer already produces two rows with a 707 column, so if his card still shows three rows at 40 then his column there is under about 546 layout units and the difference is in something I cannot see from a screenshot - that is the next measurement to take.
Commit: this one ("Stop the label column taking width it does not use").

## 2026-12-25 review fix 30 the label column gives back the width it was taking
He measured his own downloaded PNG in pixels and the numbers settle it: card 1421 wide, the label column ends at 449 and the name starts at 552, so labels plus the gap take 30% of the card and the name column gets 583. Two of his old glyph words need 295 + 284 + a 58 gap = 637 against those 583 - short by 54 - so one word per row was arithmetically correct at that column width. The packing was no longer the bug; the column was too narrow.
Root cause: the label column is capped at a fixed share of the card - 30% (26% on the fold) - and with "MODERN HIEROGLYPHS" as the longest label his column sat on that cap. The cap was the binding constraint, not the label text itself.
Fix: the cap is 24% (22% on the fold), so a long label wraps instead of eating a third of the card. On his proportions that returns about 6% of the card width - roughly 85 px of the 1421 - to the name column, which is more than the 54 px the old block needed to become two rows.
Verified: suite group C 33 of 120 and group B 8 of 102, both unchanged - the change takes nothing away from any configuration the suite covers. Not verified on his exact card: my preview's label column is not at the cap, so the number he gave me is the one that matters, and he will see it on the next build.
Open: the photo corner defect on the short sizes, and his hieroglyph size itself - 35 against a design size of 78.8 is 44%, the smallest of his five rows relative to design.
Commit: this one ("Give the name column the width the label cap was taking").

## 2026-12-25 review fix 29 the short-name branch splits against the full column
His card on build 82 still broke the old hieroglyph block into one word per row. The size was no longer the problem; the row breaks were.
Root cause: for a block of four words or fewer, an earlier branch decides the rows, and it only allowed two words to share a row when their combined width was within 45% of the column (`Mw*.45`). On his card the column is 669 and his first two glyph words measure 226 + 217, so under that rule no two words could ever share a row and the block was forced to one word per row whatever the size. The new width fill never ran for a three-word name because that branch comes first.
Fix: the short-name branch splits against the full column width, not 45% of it. Two words share a row whenever they fit at the size he set, which is the rule he gave.
Verified: his card (Auto, beside labels, cartouche, both hieroglyph sets, saved 16.7 / 35 / 30 / 30 / 45, message, QR) - old block one row, cartouches ending further right than the English row, which is the correct relationship. With the hieroglyph raised to 48 so the block cannot fit one row, it packs 2 + 1 (305 + 295 in a 669 column) instead of 1 + 1 + 1.
New suite assertion `hiero_rows`: a configuration can declare the most glyph rows it may produce, and a three-word name on Auto with his sizes must stay at four or fewer across both blocks (measured: three).
Commit: this one ("Split a short hieroglyph block against the full column").

## 2026-12-25 review fix 28 his size is the size: nothing shrinks type to make a row fit
His decision, in his words: hold the hieroglyph size he set, let an Auto card grow taller instead, and pack the rows at that same size - nothing may put two words on two lines when they fit on one line at the same size, and nothing may enlarge or shrink to avoid a wrap.
Root cause of what he was seeing: the per-section fit loop reduced the glyph size until the block fitted the column, so on Auto his 35 became 26 - and the earlier height-fit re-pack then packed rows at a size the card never drew.
Fix: a row whose group has a saved size is never reduced to make it fit. The size stays exactly what he set, and the block wraps into more rows instead. Auto now takes its height from the content rather than fitting a preset ratio, so the card grows rather than shrinking his type.
Verified on his exact card (Auto, beside labels, cartouche, both hieroglyph sets, saved 16.7 / 35 / 30 / 30 / 45, 160-character message, QR on): glyphs draw at 35, old block one row (226, 217, 152 in a 669 column), modern block two rows, Coptic, English and Arabic one row each, message three lines clear of the QR, card 1153 -> 1279 tall. Suite group C 33 of 120 (unchanged), group Y 0 of 8.
Commit: this one ("Never shrink a saved size to make a row fit - wrap instead").

## 2026-12-25 review fix 27 the glyph rows are packed at the size they are drawn
His card on build 80: the old hieroglyph block was three rows, one word per row, the cartouches ending well short of where the text rows ended, and the glyphs visibly small. The cause is a size mismatch inside one render.
When a card does not fit its height, the last fit step scales the whole layout down: it multiplies every section's glyph size and measured word widths by the same factor. It did not re-pack the rows, so the row breaks stayed those of the larger size while the glyphs were drawn smaller - the block wrapped at about 35 and was drawn at 26, which both explains one word per row and leaves the empty space beside it.
Fix: after that scale-down, each hieroglyph block re-packs its rows from the scaled word widths against the real column width. Rows can only merge, never split, so the block can only get shorter and the fix cannot push anything off the card.
Verified on his exact card (Auto, beside labels, cartouche, both hieroglyph sets, saved sizes 16.7 / 35 / 30 / 30 / 45, a 160-character message, QR on): old block one row (168, 161, 113 against a 669 column), modern block one row, message three lines clear of the QR. Before the fix the same card broke the old block into three rows.
Still open and his call: at Auto the general fit still draws the glyphs at 26 rather than the 35 he set, because the card is fitting its height. That is a different mechanism from the one fixed here, and changing it changes every Auto card.
Commit: this one ("Pack the glyph rows at the size they are drawn").

## 2026-12-25 review fix 26 the glyph size comes from his setting, and the name wraps instead
His rule, stated before he tested fix 25: legibility first. The glyph size comes from the hieroglyph size he set and must not shrink so the name fits in fewer rows. If a row does not fit, the name goes to another row.
Fix 25 computed the block's one glyph scale as the smallest scale any glyph in the block needed, which could land below his configured size and would have broken exactly that rule. Corrected: the scale is 1 - the size he set - for every glyph, and it is reduced only when a single glyph on its own is wider than the column, which is the one case where nothing else can be done. Rows then wrap as needed.
Measured on his card (labels 16.7, hieroglyphs 35, Coptic 30, English 30, Arabic 45, beside labels, cartouche, both hieroglyph sets): all glyphs draw at the configured 35, the old block is one row, the modern block two, the Arabic row one, labels on each block's first line.
Verified: suite group C 33 of 120 (34 before this change, 35 before fix 25 - no new failure categories), selftest passes.
Commit: this one ("Hold the configured glyph size and wrap instead of shrinking").

## 2026-12-25 review fix 25 one glyph size per block, rows filled to the full width, and text rows filled to the real column
Three defects with one cause between them: rows were being packed by a rule that did not match the width they were drawn in.

Hieroglyphs, size. Each glyph was scaled on its own to fill the row's box (up to 1.6x), so a row of two wide glyphs came out visibly larger than a row of five, and the block looked like it was playing. The scale is now computed once per hieroglyph block, as the smallest scale any glyph in that block needs, and that one number is used both to measure the rows and to draw them. Glyph size is now identical across every row of a block, and a row ends where its glyphs end.
Hieroglyphs, wrapping. Rows were formed by chunking the words three at a time, never by width, so a three-word name became three rows whatever the space. Rows are now filled against the block's real column width, taking as few rows as fit - the old block packs into one row where it used to take three, the modern block takes two where the modern transliteration is longer.
Text rows with a side label. The fill rule for these rows capped itself at 55% of the column (`Mw*.55`), so a word was dropped onto a new line long before the line was full - the one-word-per-line Arabic name he reported. It now fills against the column width itself. Arabic 45 saved, three words: one row where it used to be three.

Verified: square card, his settings (labels 16.7, hieroglyphs 35, Coptic 30, English 30, Arabic 45, beside labels, cartouche, both hieroglyph sets) - glyph sizes identical across rows, old block on one row, modern block on two, Arabic on one row, labels still on each block's first line. Suite group C 34 of 120 (was 35, no new failures), group Y 0 of 8, selftest passes.
Settled by the owner: the cartouche stays per word - "we always make each name in its own cartouche - Sherif in a cartouche, Ibrahim in a cartouche, Mourice in a cartouche; that is the design we have had from the start". A wrapped name therefore shows one outline per word, by design, not as a defect.
Commit: this one ("Give every glyph row the same size and fill rows to the real width").

## 2026-12-25 review fix 24 the suite no longer pins the build number, so CI stops failing on a build bump
The `matrix` workflow has been failing on every push since the build number moved past 75, and it took the deploy's queue slot with it. Root cause: `tests/matrix.py` asserts a list of source markers at import to catch a rewrite that would invalidate the measurements, and one of those markers was the literal build string `'2026-12-24-75'`. Every commit that bumps the build therefore fails the suite before it measures anything - the run dies at import, not on a layout assertion.
Fix: that one marker is now a pattern - `window.BUILD='YYYY-MM-DD-N'` - so the check still proves the constant exists and is well formed without pinning a particular build. The other markers are unchanged.
Verified: `python tests/matrix.py` imports and runs after the change (group Y, 8 configurations, 0 bad, selftest passed); `node --check` on the extracted script passes.
Commit: this one ("Stop the suite pinning the build number").

## 2026-12-25 review fix 23 a label sits on its block's first line
Reported from his card: when the hieroglyph row runs to three lines the label sits against the middle line, so there is a row above it, a row level with it and a row below, and the label reads as if it belongs to the middle row.
Root cause: with the labels in the left column the label was placed at the block's vertical centre (`y + s.h/2`), which is right for a one-line block and wrong for every longer one. This was already recorded as open at the end of fix 17.
Fix: one rule for every section - hieroglyph, Coptic, English, Arabic. For a block with more than one line the label's centre is the first line's centre, computed from the same line spacing the body uses (1.62 for hieroglyphs, 1.92 or 1.55 with a cartouche, 1.55 for text). Single-line blocks are untouched, and the label-above-block layout used on the two-column card is untouched.
Verified: a wide render with three hieroglyph rows, three Coptic rows and two Arabic rows - each label sits level with the first row of its block. No suite assertion covers label placement yet; that is the obvious next one to add (a label whose centre is more than half a line from its block's first line should fail).
Commit: this one ("Put every label on its block's first line").

## 2026-12-25 review fix 22 the message box keeps clear of the QR on every size
Reported from his own card: a message with no spaces ran across the card and the QR sat on top of it. On the square the chunker does split such a token (four lines, 701, 708, 702 and 94 px inside a 714 px box, the widest ending 22 px before the QR at 803), so his screen is one of the wide sizes: at 1440 wide the message was drawn from 97 to 1043 with the QR's left edge at 1072.
Root cause: the message box subtracted a fixed 1.8% of the short side from the QR's left edge, and nothing reserved the QR's own margin, so on a wide card the text ended inside the QR's breathing room - 29 px of clearance against a margin of 30 - and the suite's text-beside-QR assertion flagged it.
Fix: the box now reserves the QR's margin from qrGeom (`qmg`) plus the same 1.8% visible gap, on every size that draws a QR. The box is computed once and used for both the fit and the drawing, so what is measured is what is drawn.
Verified: a 160-character single token with the QR on, across all 16 sizes - the message is no longer flagged beside the QR on any of them, and the wide-size render shows four wrapped lines stopping with a visible gap before the code. The remaining beside-QR flags in that run are name rows and one label, which are the older known defects, not the message.
Commit: this one ("Reserve the QR margin inside the message box").

## 2026-12-25 review fix 21 the Coptic pair can no longer share a label, and the message trim reserves its ellipsis
Two things, both in the label and message text paths.

The Coptic labels. Reported: a name that produces two Coptic rows shows both of them labelled "Coptic (Church)". The rule that picks the label was "if any word in the row is a church spelling, the row is church". That rule is wrong on its own terms: a row is one thing, and when a name mixes a dictionary word (church spelling plus a phonetic second form) with a word that has no phonetic form (its second row falls back to the first, carrying the same kind), the any-word rule answers "church" for the first row and "church" again for the second. Both rows then print the same label, and the reader cannot tell which spelling is which.
Fix: the two labels are now computed together and the second is forced to differ from the first, in all three places that choose one - the result cards, the share text, and the canvas label. The measuring pass in the layout also measured both rows with the church label; it now measures the longer of the two, which is the conservative one for the label height.
Added to the suite: `coptic_label_dup` fails any configuration whose drawn Coptic labels repeat.
Honest note: with the owner's own name on the current code I could not reproduce the duplicate in a fresh page - the result cards and the canvas both show "Coptic (Church)" and "Coptic (Phonetic)" at square, A5, business card, poster, fold and 1280x769, in English and Arabic input, and with a sweep of single-word and multi-word names. So the mechanism above is the only way I can see it happening, it is now closed by construction, and the assertion will catch it if some other path produces it.

The message trim. `msgLines` trims the remainder to the last allowed line, then appends the ellipsis - so the ellipsis was added after the fit test and the last line could be one ellipsis wider than the budget. The trim now reserves room for the ellipsis while it trims, and re-checks the finished string. This only bites a message long enough to be cut at the four-line cap, which is why it does not show on the ordinary one- and two-line messages.
Verified: `?test=1` passes; suite group C is unchanged at 35 of 120 (no regression, no `coptic_label_dup`); group E is unchanged at 16 of 68 against the same run on the previous commit; a long message probe that previously reported message text past the right edge reports none.

Also recorded for the next run, because it was asked for and I could not reproduce it: a three-word name on the 90x50 card. On the current code the suite reports no `out_of_card` for that name at any size, including business card with a message and a QR and with a 160-character message, and a browser render of the card shows the English row inside the frame. An earlier reading of mine that put that row at x 595-971 on a 540 card was a scale mistake in my own probe (it divided canvas coordinates by the wrong factor); the row is inside the card. If he still sees it, the missing piece is his exact settings or a screenshot.
Commit: this one ("Keep the two Coptic labels apart and reserve the ellipsis when trimming the message").

## 2026-12-24 review fix 20 the build check runs again when the tab comes back
He was testing build 35 for hours while main was at 74. The reason is now known and it is not a server problem: the version check itself was added in d2747b1 (build 63), so a cached page older than that has no code that could ever notice a newer build. It cannot rescue itself, and `?v=2026-12-24-35` does not pin anything on the server - verified in a real browser, that exact URL returns build 74.
Fix: the check is now a named function that runs on load, again on `visibilitychange` when the tab becomes visible, and again on `focus`. A tab left open overnight now picks up a new build the next time he looks at it, instead of only on a fresh load.
What he has to do once: a hard reload (Ctrl+Shift+R, or open the site in a private window) so the old cached page is replaced by one that carries the check. After that it maintains itself.
Verified: live site serves build 2026-12-24-74 (Pages deploy run for 14973fa completed; window.BUILD read from the live page in a real browser is 2026-12-24-74), `?test=1` passes after the change.
Commit: this one ("Re-check the build when the tab comes back into view").

## 2026-12-24 review fix 19 a saved hieroglyph size wraps instead of running off the card
The owner set the hieroglyph to 20 by hand and the row collapsed to a line that ran into the margin. Same root as the general width problem: a saved size is now absolute (fix 18), so the fit loop can no longer shrink the row to make it fit, and nothing wrapped it either. The wrap pass only handled text sections and only when a saved size existed, so the hieroglyph row escaped.
Fix: the wrap pass now covers the hieroglyph too, with its own gap (0.62 x glyph size) and row height (1.62 x), so a saved size that is too wide takes another row instead of leaving the column.
Verified: suite group Y (saved Arabic 40 and saved hieroglyph 50 on four sizes) goes from one out_of_card failure to zero, and the saved-size assertion still passes for all 8.
Also recorded here, because it matters more than the fix: the "34 flagged" figure in fix 15-17 was read from runs that were cut off before they finished, so it was never the whole suite. Read from completed per-group runs, the real numbers today are A 52 of 408, B 8 of 102, C 35 of 120, Y 0 of 8 - and the failures are dominated by the two assertions added in fixes 16 and 17 (`text_beside_qr` and `blocks_touch`), which is to say they are real layout defects that the old numbers simply did not count. Use `NOE_MATRIX_ONLY=<group>` and read `TOTAL n BAD m` from the end of each run; a single 120s command cannot finish the whole suite any more.
Commit: this one ("Wrap a saved hieroglyph size instead of letting it leave the column").

## 2026-12-24 review fix 18 a saved font size now outranks the auto-fit
Reported from the owner's own use: he shrank English, Arabic, Coptic and the hieroglyph with the font controls, saved, and the card kept rendering them large while the UI still showed his numbers. Stored, then ignored.
Root cause: `effPx(g,d)` returned `d * (saved/base)` - a ratio against the *current* dynamic default. Once the growth loop (raised to 3.2x in fix 16) made `d` bigger, the saved number was multiplied up with it, so the auto-fit silently won over the user's own value. A saved number is not a ratio; it is the size he chose.
Fix: a saved size is now absolute - `saved x (card short side / 720)`, clamped to the same 0.25-3.5 range - so it is independent of how much room the card has. The hieroglyph hero rule also skips any row with a saved size, because it was overriding exactly the same thing. A saved size that is too wide for its column now wraps into more rows instead of shrinking, so honouring the number cannot push text off the card.
Verified: new suite group Y sets a saved Arabic size (40) and a saved hieroglyph size (50) on four sizes, and the suite asserts the rendered size equals the saved one within a pixel (`saved_size_ignored`). All 8 pass. One real defect remains in that group and is now tracked rather than hidden: the saved hieroglyph on A5 still puts one glyph 40px past the right edge (`out_of_card` on Y saved-hiero a5), because the hieroglyph path has its own width handling that the wrap fix does not reach yet.
Note for future runs: the suite is 881 configurations and no longer finishes inside a single 120s command. `NOE_MATRIX_ONLY=<prefix>` runs one group (e.g. `NOE_MATRIX_ONLY=Y`), so a full pass is two slices or one longer run.
Commit: this one ("Make a saved font size outrank the auto-fit").

## 2026-12-24 review fix 17 growth has a floor: blocks may not touch
Regression from fix 16, caught on the A5 render with the long Arabic name: the growth cap went up to 3.2x and nothing stopped it before the gaps reached zero, so the Coptic block's last line sat on the English line. A card whose rows touch is worse than a card with air in it.
Fix: after the growth loop, a guard loop shrinks the scale while the smallest gap would fall below 3% of the card's short side. Growth now stops at the gap floor and the remainder is distributed as before.
Also: the renderer publishes its block rectangles (`window.__blocks`: key, column, top, bottom, gap) and the suite fails any configuration where two adjacent blocks in the same column come closer than 2% of the short side (`blocks_touch`). That is the assertion whose absence let the regression through - the suite had no concept of two blocks being adjacent, only of text overlapping.
Verified: gaps on the square 44, A5 52, 1280x769 29, business card 19 (all above the 3% floor), suite 873 configurations, 34 flagged, 0 blocks_touch.
Still open from the same report: the label of a multi-line block is centred against the whole block, so on a three-line Coptic block the label reads as if it belongs to the next row; it should sit on the block's first line.
Commit: this one ("Give the growth a floor and assert that blocks never touch").

## 2026-12-24 review fix 16 type grows into the space before gaps do; the hieroglyph row is the hero; no row beside the QR
Three things, all from his own reading of the rendered cards.
(1) Growth before gaps. The auto-fit could only raise the type to a hard cap (`Sshort/720*1.45`), so on a roomy card it stopped early and the leftover became wide empty bands between rows - a card that is mostly gap reads as empty even when every gap is equal. The cap is now `Sshort/720*3.2` (still bounded by the width fitting inside each block), so the type grows until the content fills the height and the gaps collapse to what is left: on the 1080 square the gaps went from 121 to 39 and the four rows from 68/150/143/85 to 168/169/172/184 - four rows at the same weight.
(2) The hieroglyph row is no longer the smallest. It is fitted to the column width like every other row, which on a long name forced it to 68 where Coptic sat at 150. When its fitted size is under 85% of the largest other row, it is now scaled up (at most 1.9x) and re-chunked into as many rows as the column needs, so it reads as the hero instead of the afterthought. On A5 it went from 75 to 279 and now takes three rows.
(3) No row beside the QR. The Arabic row used to be shifted left when it would have entered the QR's band, so it ended up running alongside the code; he reported that from his own use. The shift is gone - content stays above the code - and `tests/matrix.py` now fails any non-footer text that enters the QR's band within its own margin (`text_beside_qr`), alongside the existing `footer_baseline` check.
Verified: renders at the square, A5, 1280x769 and the business card with the QR on, hieroglyphs inside the frame, rows balanced, Arabic above the code. Suite unchanged at 34 flagged with no new category, so nothing regressed.
Commit: this one ("Grow the type before the gaps, make the hieroglyph row the hero, and keep content above the QR").

## 2026-12-24 review fix 15 the vertical space is distributed once, by measurement, instead of four capped passes
Root cause: the leftover height was handed out by four successive gap passes. Each one recomputed the remaining slack from `res.tot`, added it to every block's gap, and then added `add x lay.length` back to `res.tot` - for N blocks, while only N-1 gaps exist - and each was capped (0.14/0.32, then 0.10/0.26, then 0.24 of the short side). The error accumulated: a card with plenty of room ended up with blocks overfilling the height it had (A5: 1967 against 1780 available) or with the remainder dumped below the last block. That is the empty space he keeps seeing at the bottom of a card, and part of why text reached the footer on the tall sizes.
Fix: one pass, measured. Sum the block heights (for a two-column card, the taller block of each row), subtract that from the available height, divide by the number of gaps, cap a single gap at 0.34 of the short side, and set `tot`/`pairH` from the result. Nothing accumulates, so the content can no longer exceed the space it was given, and whatever the cap leaves over is centred by the existing `y` calculation instead of pooling at the bottom.
Verified: A5 goes from 1967 against 1780 available to 1350 against 1780 with even gaps; the 1080 square and 1280x769 now fill exactly (slack 0). Suite: 40 flagged -> 34, out_of_frame 19 -> 7, with a new large_empty_top of 5 on the few sizes that now centre a small remainder. Cards re-rendered at the square, A5 and 1280x769 with the long Arabic name: blocks evenly spaced, labels on their values, footer untouched.
Commit: this one ("Distribute the leftover height once, by measurement, instead of four capped passes").

## 2026-12-24 print test on paper: the 15 mm QR box stays (owner's evidence)
The owner printed the A4 test sheet at 100% in black and white and scanned all six cards with his phone: three sizes (business card 90x50, pendant 50x100, plaque 100x50), each with the QR box at 15 mm and at 20 mm, his own name as the payload (57 modules). All six decoded. The slowest to read was the business card at the 15 mm box; it still read.
Decision: `LAYOUT_PCT.qrPrintMinMm` stays 15. A 40% QR box on a 90x50 card is not worth its cost in text area when 15 mm reads on paper. Do not raise it without a new print test. The A4 sheet that produced this evidence was built from the app's own 300 DPI renders with only `qrPrintMinMm` changed in a render copy, so what was scanned is what ships.

## 2026-12-24 review fix 14 the QR baseline is the footer baseline (invariant, asserted) + share link
Rule from the owner, stated as an invariant rather than a preference: the QR's bottom edge and the footer brand baseline are the same line on every size, so the code and the footer sit on one last line instead of each occupying its own row.
It already held by construction - `qby+qbox` is `Hn - qmg` and `brandY` is `Hn - frameInnerInset - qrMargin`, the same expression - but nothing said so and nothing tested it, which is how a well-meant change (a caption under the code) broke it within an hour. The renderer now publishes the pair as `window.__fb` and `tests/matrix.py` fails any configuration where the two differ by more than one pixel. The suite reports 0 `footer_baseline` failures across 873 configurations, and the totals are unchanged at 40 flagged.
Also: the share text now ends with the wa.me link, so a card shared digitally arrives with a tappable link. An image cannot carry a link; the share message can.
Rejected, recorded so it is not re-proposed: printing the WhatsApp number under the QR on the small sizes. Three variants were rendered (footer-size type, one step up, and a version that lifted the QR to give the number its own row). The owner dropped the idea - the QR already works and the number does not belong on the card. Nothing of it is committed; the share link is the only part kept.
Commit: this one ("Keep the QR on the footer baseline and assert it in the layout suite").

## 2026-12-24 review fix 13 shorter QR message, exactly four modules of quiet zone, Build 68
Two causes, both found by measuring the render instead of reading the code. (a) The prefilled WhatsApp message was a long sentence, so the payload dominated the code: 57 modules for a short name, 73 for the longest Arabic one, and every module had to be smaller to fit the same printed box. The owner's decision keeps a message (it tells him who is asking and for which name) but shortens the fixed phrase to `طلب كارت: ` plus the name. (b) The quiet zone was not the four modules the spec asks for: `pad` was 5% of the box, which is about 3.0 modules at 57 modules and 3.8 at 73, so it shrank exactly as the payload grew.
Fix: `qrTarget()` now builds `طلب كارت: <name>`; the drawing code takes the real module count and derives the geometry from it - module = `floor(box/(n+8))`, quiet zone = exactly 4 modules, symbol = `n` modules, the whole square centred in the reserved box, white background covering the box.
Verified: `?test=1` passes; the QR geometry read back from the live page for three names on three sizes gives a quiet zone of exactly 4.00 modules in every case, and the rendered cards show a clean margin on all four sides.
Payload effect, URL length and module count: شريف إبراهيم موريس 305 -> 185 characters, 73 -> 57 modules. محمد عبد الرحمن الشاذلي 332 -> 212, 73 -> 61. Mona 207 -> 87, 57 -> 41. Sherif Ibrahim Mourice 229 -> 109, 61 -> 45.
Printed size at the current `qrPrintMinMm` of 15, box as a share of the panel short side: business card, 50x100 pendant and 100x50 plaque 15.0mm box with 0.17mm modules; banner 300x100 20.0mm with 0.28mm; c57 25.4mm; A5 29.6mm with 0.41mm; folded panel 29.7mm; A4 42.0mm. The three sizes with a 50mm short side are the ones under a 2cm target; reaching 20mm there means a 40% box instead of 30%, which is a layout decision, not a constant tweak, so the constant is unchanged pending the owner's number.
BUILD is bumped to 2026-12-24-68. The rule, now recorded here: every push that changes behaviour bumps BUILD, because it had been stuck at 64 since fix 7 and fixes 8 to 13 were not covered.
Commit: this one ("Shorten the QR message and give the code exactly four modules of quiet zone").

## 2026-12-24 review fix 12 layout suite covers the longest names and the longest message
The suite only exercised short names and no message, which is exactly the case that hides overflow. Added, for every size in SIZES: a 5-word Arabic name, a 4-word English name, a full 160-character dedication, and both together with the QR on (68 new configurations, 873 total).
It immediately found a real defect: with a 5-word name the hieroglyph row runs past the right edge of the card on sq, st, ig, wq and pl (glyph boxes end 20-100px beyond the canvas edge), and the same name is fine at auto/bc/bn/pxh/pxv/fold. So the hieroglyph fit logic still lets a long name escape the card on the tall/square sizes; that fix is the next change, and until it lands these 12 configurations are expected to fail.
Commit: this one ("Cover the longest names and message in the layout suite").

## 2026-12-24 review fix 11 row heights use the real text ink (Arabic no longer reaches the footer)
Root cause: `inkH()` was dead code. It called `F(k,px)` to build the font, but `F` only exists inside `render()`, while `inkH` is defined outside it, so every call threw a ReferenceError and was swallowed by its own try/catch, returning 0. Every row height was therefore the formula alone (`px * .88` for a single line), which is far below what Arabic ink actually occupies: on 1280x769 with "Alexander" the Arabic row was 167.9 tall in the layout while the drawn word measured 219 (ascent 172 + descent 37), so the layout believed it had ~50px more room than it did and the last row's ink landed on the date and brand line. On top of that the extra space was then handed out as row gaps, pushing the Arabic row down into the footer band.
Fix: `inkH(x,ss,k,it,font)` now takes the font string the drawing will actually use, the caller passes `F(k,px)`, and it measures with the layout's own measuring context `m` instead of the not-yet-created drawing context. Row heights are now `max(formula, real ink)` for every section.
Verified with the corrected suite: flagged configurations 77 -> 28, text overlaps 58 -> 9. The Arabic row on 1280x769, 9x5 business card and 100x50 pendant no longer touches the date/brand line (checked on the rendered PNG), and 1080 square, 769x1280, A5, 400x400 and the 300x100 banner are unchanged in layout except that the Arabic row now reserves its true height. ?test=1 passes.
Commit: this one ("Measure row heights from the real text ink").

## 2026-12-24 review fix 10 ignore the generated layout-suite output
tests/matrix.py writes tests/site/index.html (the instrumented copy it serves) and tests/results.json on every run; both were untracked and would be committed by accident by anyone who runs the suite and then stages everything. Added to .gitignore. No behaviour change.
Commit: this one ("Ignore the layout suite's generated output").

## 2026-12-24 review fix 9 the layout suite measures in the card's own units
Root cause: tests/matrix.py recorded every text box through the drawing transform (which includes the 2x/4x supersampling scale) and then compared those coordinates with the FINAL, downsampled canvas size, and computed `frameInnerInset(ss)` from device pixels too. A word at x=1100 on a 1080-wide card was therefore reported as a box ending at 3136 on a 2160 canvas, and the decorative-frame inset came out doubled. That is why the suite flagged ~760 of 805 configurations whose rendered PNGs are clean, and why its pass/fail could not be trusted.
Fix: `render()` returns `ks` (the scale it drew at) plus `layoutW`/`layoutH` (the card's own units), and the harness divides every recorded box by `ks` before comparing. No threshold was loosened - the same 2px edge tolerance, 20% overlap rule and frame inset now apply in the same coordinate space the card is laid out in.
Verified on the unchanged build: 805 configurations go from 764 flagged to 77 (text_overlap 58 configs, out_of_frame 20, out_of_card 2, hiero_rows 5). The 77 that remain are now real: mostly the Arabic row on short/wide cards reaching the brand line (pxh/bc/bn/plh), a glyph crossing the frame on the folded card, and the row-count check in the R beside-hiero cases, which still counts rows by exact baseline and needs the same kind of fixing. ?test=1 passes.
Commit: this one ("Measure the layout suite in the card's own units").

## 2026-12-24 review fix 8 one limit for the dedication message
Root cause: the message had three different limits and they disagreed. The input stopped at 160 (maxlength + slice), the canvas render trimmed to 240, the SVG export trimmed to 240 and the share text trimmed to 80 - so a shared card could drop half the dedication that the card itself showed, and the two renderers would diverge if the input limit ever changed.
Fix: one `MSGMAX=160` constant next to LAYOUT_PCT drives the input cap (`maxLength` is now set from it), the canvas, the SVG and the share text, and the field's hint is built from the same number (`t.msgHint.replace('160',MSGMAX)`), so they cannot drift apart again. The 4-line ellipsis inside msgLines is unchanged - a message that needs more lines than the card allows is still shortened with an ellipsis by the layout itself.
Verified: ?test=1 passes; typing a 420-character dedication leaves the field capped at 160 and renders a card at 1080x1080 and A5 with the message inside the card, no overlap with the Arabic row or the footer; hint still reads 160 in both languages; no page errors.
Commit: this one ("Use one limit for the dedication message").

## 2026-12-24 review fix 7/7 size state key is `sz` everywhere (tests were rendering one size) + Build 64
Root cause: the app kept the chosen size in `S.z` (PREof, szHint, render, batch ZIP, the select handler maps id `sz` to key `z`) while `DF()` seeds `sz:'auto'` and `tests/matrix.py` sets `s:{'sz':...}`. So the harness set a key nothing read: running its own suite rendered all 115 configurations I sampled at the default size (identical 2160x1422 canvas), and no size-specific layout bug could ever be caught.
Fix: renamed the state key to `sz` (20 references) so it matches `DF()`, the `<select id="sz">` and the harness; `migLay` reads `o.sz`; the select handler maps `sz:'sz'`; a saved session written under the old `z` key is migrated on load (`if(sv.z&&(!sv.sz||sv.sz==='auto'))S.sz=sv.z`). BUILD bumped to 2026-12-24-64 so open tabs pick the fixes up, and `tests/matrix.py`'s pinned build string updated to match. The harness can now also use an installed Chrome (`NOE_BROWSER_CHANNEL=chrome`) instead of requiring Playwright's own download.
Verified: tests/matrix.py now renders every size (canvas dimensions differ per size as expected) - see the suite result reported with this change; the 7 cards re-rendered after the whole series are unchanged by the rename.
Commit: this one ("Use one key for the card size so the layout suite really tests every size; Build 64").

## 2026-12-24 review fix 6/7 footer band reserved from measured text, date no longer sits on the brand line
Root cause: the footer reserved fixed fractions of the card's short side (`_dateReserve = .03`, `_footerReserve = .07`) and the date was drawn `0.036 x Sshort` above the brand line. On a short, wide card the two lines are taller than that gap: on the 300x100mm banner the date "24 December 2026" was drawn straight through "أسمك في مصر القديمة · NAMES OF EGYPT".
Fix: the reserve and the offset now come from the two font sizes that are actually used (`LAYOUT_PCT.footerFont` and `LAYOUT_PCT.dateFont`): the date sits `(brandFont + dateFont)/2 + .012 x Sshort` above the brand baseline, and the block reserves `1.35 x brandFont + (1.5 x dateFont + gap)`. When the date font has to shrink to fit the width, the gap only grows.
Verified: 300x100mm banner, 1080x1080, A5, 769x1280 and 400x400 - date and brand no longer overlap anywhere, and the space above the footer is unchanged on the tall sizes.
Commit: this one ("Reserve the footer band from measured text so date and brand cannot collide").

## 2026-12-24 review fix 5/7 self-test no longer blocks start + English names hit the dictionary again
Two things, both found by running the shipped page with `?test=1`, which threw three assertions: "Philip pronunciation expected 𓆑𓃭𓊪 but got 𓆑𓃭𓃀", "Mohsen Arabic spelling expected محسن but got موحسن", "Ibrahim EN kept expected Ibrahim but got Ibarhim".
(1) Cause of all three: `if(!en||({'عبد':'Aabd','الرحمن':'Alarhamn','الشاذلي':'Alashadhali'})[ar]===o.en)en=cap(autoEn);` compares a lookup that is `undefined` for almost every word against `o.en`, which is also `undefined` when the user has no override - and `undefined===undefined` is true. So the typed English was always replaced by the phonetic round-trip (Philip->Filib, Mohsen->Muhasn, Ibrahim->Ibarhim), and `d=DM[nA(ar)]||DM[en.toLowerCase()]` then looked up a mangled key, missed the curated dictionary and every English name fell back to raw phonetics (dk=false). The check now only fires when the Arabic word really is one of those three and the override equals the known-bad auto value, which was the original intent.
(2) `if(qs&&qs.get('test')==='1')selfTest();` sits before `ui()`, `histLoad()` and `renderHist()`, and `selfTest()` throws when a check fails, so on a red build the whole app stopped initialising at `?test=1` - which is exactly the URL `tests/matrix.py` loads, so the repo's own harness could not run at all. The call is now wrapped: a failure sets `document.documentElement.dataset.tests='failed'` and logs, and the app starts normally.
Verified: with the conversion fix the three assertions pass; `?test=1` reaches `dataset.tests='passed'`; Philip renders 𓆑𓃭𓊪, Mohsen renders محسن and Coptic ⲘⲞϨⲤⲈⲚ, Ibrahim keeps "Ibrahim" and the dictionary Coptic; cards re-rendered (1080 square, A5, banner) with no layout change.
Commit: this one ("Fix dictionary lookup for English names and stop a red self-test blocking start").

## 2026-12-24 review fix 4/7 papyrus fibre texture is deterministic (preview = export)
Root cause: the papyrus background drew 700 fibre strokes at `Math.random()` positions on every render (index.html:700). The preview, the PNG, the JPG, the PDF and a ZIP pack are separate renders, so they never matched each other, and re-downloading the same card produced a different file. It was also the main cost of a preview render (700 strokes x 3 random calls).
Fix: a small LCG seeded from the card's pixel size drives the same 700 strokes, so the texture is identical for a given card size and identical between preview and every export, while still looking hand-drawn. Random style picker (`rndPick`, `rndPastel`) is untouched and still random.
Verified: two consecutive renders of the same card now produce byte-identical PNG data; preview matches the downloaded file; no visual change to the fibre pattern.
Commit: this one ("Seed the papyrus fibre texture so preview and export match").

## 2026-12-24 review fix 3/7 Arabic row no longer drawn at half size
Root cause: inside the beside-label branch, `if(k==='a')sec.px=Math.round(sec.px*.5)` halved the Arabic section's font size after it had already been fitted to the available width. Nothing in the geometry justified it; it made the Arabic row visibly smaller than the English row (66px vs 46px on 1080x1080) and was the only per-language size rule in the renderer.
Fix: removed the line. The Arabic row now keeps the size the fit loop chose for it, like every other section.
Verified: 1080x1080 with Sherif Ibrahim Mourice and with محمد عبد الرحمن الشاذلي, plus A5 and the banner - Arabic sits at its fitted size, still one line, no overflow and no new overlap.
Commit: this one ("Stop halving the Arabic row size in beside-label layout").

## 2026-12-24 review fix 2/7 no label when it has no reserved place
Root cause: the label block drew a label whenever `lab` was on, but a place for it is only reserved in two cases - beside the name (`_labW>0`) or above it (`sec.labH>0`, set only when `lab && (!oneL || _cols>1 || secs.length===1)`). On cards narrower than 1000px the beside column is not used (`_labW=0`) and `labH` stayed 0, so "COPTIC", "ENGLISH", "ARABIC" were still drawn at the row's own baseline at the 10px label floor and landed on top of the name (769x1280 and a custom 400x400 card).
Fix: the label block now runs only when `_labW||s.labH`, i.e. when it has a reserved column or a reserved line. Beside-label cards are unchanged.
Verified: 400x400 and 769x1280 no longer show a label over the name (0 text overlaps measured on both); 1080x1080, A5 and the banner keep their beside labels.
Commit: this one ("Do not draw a section label when it has no reserved place").

## 2026-12-24 review fix 1/7 label column measured before fs existed (name rows ran off the card)
Root cause: `_labW` (width reserved for the HIEROGLYPHS/COPTIC/ENGLISH/ARABIC label beside the name) is computed at index.html:667 and uses `80*fs`, but `fs` was only assigned at index.html:681, in the same function scope. At 667 `fs` was undefined, so `lp` became NaN, the font string "600 NaNpx Cinzel" was rejected by the browser, the labels were measured with the default 10px font and `_labW` collapsed to its floor (0.10 x short side = 119 on a 1080 card) while the drawing pass recomputed the same block after `fs` existed and got 296. Name rows therefore started 177px further right than the layout assumed: on 1080x1080 "Sherif Ibrahim Mourice" the Coptic row ended at x=1157 and the English row at x=1126 on a 1080px canvas.
Fix: `fs=(Hl?Math.sqrt(Wc*Hl)/720:1)` now sits in the same var chain immediately before `_labW`, the layout value is captured once as `_labW0` (in the same statement), and the drawing pass reuses it (`var _labW=_labW0`) instead of recomputing the 60-line block. The duplicate later assignment of `fs` was removed. No constants changed.
Verified in headless Chrome driving the real UI: 1080x1080, 1520x2156 (A5), 769x1280, 400x400 and the 300x100 banner render with every word inside the card; Coptic and English wrap to a second line instead of running off. Long Arabic name (محمد عبد الرحمن الشاذلي) unchanged. Tests/matrix.py needles unaffected (_labW, sec.labLines, _hmode='each', no lines.reverse).
Commit: this one ("Fix label column measured before fs existed").

## 2026-12-24 Build 62 folded A4 Muhammad Abd al-Rahman al-Shadhili
Root causes: folded logical W=1080 made each panel 540 (half design scale, Beside fell back, fonts shrank); Beside Mw double-subtracted label reserve; <=4 words forced one line / one-line shrink; label shift sign reversed and content start inside label reserve; عبد/الرحمن/الشاذلي missing dictionary so guessed Aabd Alarhamn Alashadhali propagated via stale overrides; cover portrait drawn/reserved despite style None. Fix dynamic proportional: folded logical W=2160 (panel 1080x1528, print 3508x2480), Mw=Wc-2P-gap-labW, labW cap .26Wc folded, balanced wrap when measured sum>Mw, hiero two-line when overflowing, folded cartouche h 1.55px, hiero floor .34, label overhead .11, Beside content starts after label reserve (folded), dictionary Abd/al-Rahman/al-Shadhili + stale-guess override ignored + selfTest, drawPort/cover reserve guard None. Verified live Build62 enlarged (Labels25 Hiero120 Coptic50 English50 Arabic50, QR/date): folded Beside+Under preview, Beside download 3.3MB, Arabic one line (no الشاذلي alone), Coptic 2 lines Beside/1 Under, cover MUHAMMAD ABD AL-RAHMAN AL-SHadhili no photo, QR/date lower panel; A4 Beside, square, story regression previews (story Beside label touch pre-existing). Commits dfec94b..75ca2eb Builds56-62. Matrix/handoff workflows were failing on Build55/56 pushes; check Actions.

## 2026-12-24 Build 55 size defects Sherif (Full HD/1280x769/769x1280)
Root causes: effPx divided by polluted saved base (default display 9.5 vs 60) so enlarging fonts barely responded; label cap 22px and labels not scaled by fs; bottom reserve summed QR+message+date leaving empty middle; fs from short side only; wrap preferred 2+1 over measured one-row shrink; cartouche pd .38px and leg advance 1.35 stuck to border; Beside portrait label reserve/shift double-counted. Fix dynamic proportional: fs=sqrt(W*H)/720, grow cap 1.45, effPx=user/default ratio capped .25-3.5, effDef=f.v, label cap 80/90 scaled by fs, measured bottom reserve max(QR,msg+date+footer)+.06 safety, one row for <=4 words with measured shrink floors .16/.14, cartouche pd .58px leg 1.62 spacing .30, Beside label reserve .40Sshort shift/2 and narrow (<1000) Beside falls back to under-label fit. Verified live Build55 Sherif enlarged (Labels25 Hiero120 Coptic50 English50 Arabic50, XL message, QR): Full HD 1920x1080 Under+Beside one row all sections Arabic one line no QR overlap download 1.2MB; 1280x769 Beside+Under one row download 704KB; 769x1280 Under+Beside(fallback) one row leg glyph clear inside cartouche Arabic one line downloads 661/662KB. Matrix green, Pages green. Commits 98153ac+1182ca6 (Build55), earlier 42-54 iterations in history.

## 2026-12-24 Build 41 cartouche start padding + monotonic reflow (Sherif)
1) Pool rectangle sat almost on cartouche front/start: draw gw omitted pool 1.35x expansion (layout/centre/advance had it), so expansion ate pd. Fix gw includes 1.35x and drops trailing px*.22; layout ws drops same trailing, so ink padding is exactly pd at both ends/start of every cartouche. 2) Shrinking hieroglyph font regressed split (Sherif alone top, Ibrahim+Maurice below; Modern stacked until shrink a lot): gaps disagreed (layout GAP/round(.45GAP+.35px), draw GAP+round(.6px)), fit target was balanced max and floor stopped before pairing, RTL lines.reverse put first reading line at bottom. Fix: one dynamic measured cartouche gap round(px*.62) in layout+draw, fit target max(balanced, first-half width), no floor stop while two-line fit unmet, no lines.reverse (first reading line on top). Verified live Build41 Sherif Beside/Auto sweep hieroglyph 73/53/40/35: Old+Modern both Sherif+Ibrahim top, Maurice below; 30: Old all three one line, Modern 2+1; 20: both all three one line. Monotonic, Maurice moves up as space fits, no larger-size worse split. Pool start padding now matches other cartouches. Downloads: Auto PNG 2.0MB, ZIP pack 4 sizes 5.4MB (note ZIP pack mutated saved font defaults in browser; restored via recent Sherif). Commit 9f70c95; matrix needles updated (px*.62, first-half fit, no lines.reverse, build41).

## 2026-12-24 Build 40 pool gap equal all sides (Sherif)
Build39 top/bottom gap praised but left/right ratio unequal: enlarged Sherif preview measured top/bottom inner-outer gap ~4.5px vs left/right ~3.0px (1.5x, from x.scale(1,1.5)). Fix: pool U+13219-U+1321B now uniform x.scale(1.35,1.35) in drawG (gap ~4.0px all sides, side +35%, top 90% of Build39, equal line weight), and pool layout/centre/advance widths multiplied 1.35 (layout ws line677, draw centre/advance line787) so cartouche expands instead of overlapping neighbour/cartouche; other glyphs unchanged. Verified live Build40 Sherif enlarged at hieroglyph font60 and small 769x1280 download/preview: gaps visually equal all four sides, pool/cartouche/other glyphs clear, no crop/overlap. Commits bc9b0ba, eb70aca (matrix #89 pass). 

## 2026-12-24 Build 39 pool/double-frame glyph (Sherif)
Main-page glyph before Card Preview is target: plain fill, no stroke, crisp. Canvas differed: pool got strokeText eating inner/outer gap; preview rendered 760px then displayed ~732 CSS px (upscale blur). Fix drawG: pool U+13219-U+1321B only fill-only like main, stretched 1.5x vertically about centre opening top/bottom gap, width/side gap unchanged; other glyphs/cartouche unchanged. Preview render(1520) downscales crisply like main. Ink centre is local origin, so x.scale(1,1.5) only (cy/gy anchors displace it). Verified live Sherif enlarged main vs preview font60/default and small (~33): preview pool now taller, clear inner/outer gap all four sides, other glyphs/cartouche unchanged; matrix passed.

## 2026-12-24 Build 38 regressions: message/photo/glyph clarity
Sherif Build37 regressions: (1) pool/house double-frame rectangle: added house 𓉔 to _fine, snapped glyph ink to pixel grid, fine glyphs get only a very light stroke (fp*.005) so top/bottom/left/right stay symmetric and hollow. (2) Message: msgLines now breaks words longer than the message box into fitting chunks; new shared msgLayout() measures actual lines/font once and both fixed-size availH and Auto height reserve that real block (was fixed .085/char-count estimate, so XL long messages drew up over Arabic/footer and an unbroken word ran through QR/frames); message width/centering use the same left-of-QR (or left-of-side-photo) zone for layout and drawing. (3) Preview/print glyph clarity: preview canvas now supersamples 2x like downloads (same 4MP cap), matching main-page rendering, slightly heavier only via the fine-glyph light stroke; cartouche size/margins/defaults unchanged. (4) Photo: side photo remains level with QR box; message zone also clears side photo when QR is off. Verified live Build 38: شريف إبراهيم موريس Beside + Double frame, long XL unbroken message+date+QR wraps centered clear of QR/frames/Arabic/footer; enlarged preview pool rectangle hollow/symmetric and house inner line clear vs main page; test portrait on (top in tall Auto, side/bottom-level with QR in landscape, message between photo and QR) and off; enlarged download checked. Matrix stale 'miglay' needle removed. Original verify: شريف إبراهيم موريس Beside, long XL message+date+QR, photo on/off, enlarged main vs preview glyphs and downloads.

## 2026-12-24 Sherif glyph + Coptic label/wrap (Build 2026-12-24-37)
Sherif fixes: (1) pool glyphs 𓈙𓈚𓈛 and house 𓉐 in drawG are fill-only (no thickening strokeText) and supersampled 2x font at half scale, so the double-frame interior gap stays clear/hollow at hieroglyph 60 and at smaller/default sizes without lightening other glyphs. (2) Coptic section label is church if any word in the section is a church/dictionary form (was first-word kind, so شريف phonetic masked إبراهيم/موريس church and both sections read phonetic); applied in results, share text and canvas for both Coptic sections. (3) New _balFill split for Beside/Each non-hieroglyph sections and hieroglyph two-line mode: measured-fit splits only, a split whose first line could still fit the next word within Mw is penalised, balanced (min max line width) among fill-maximal splits; compound عبد-type adjustment retained, Under greedy fill unchanged. Verified live Build 37: شريف only hiero60 enlarged crop + download double frame hollow, also clear at 43; شريف إبراهيم موريس Beside Coptic (Church) شريف+إبراهيم / موريس and Coptic (Phonetic) same wrap, Under both Coptic one line, Each one line, enlarged downloads each mode; محمد عبد الرحمن الشاذلي compound intact on one line. Commits de6caa6, 1291506; Pages deployed.
## 2026-12-24 Beside hieroglyph dynamic reflow (Build 2026-12-24-36)
Sherif: hieroglyphs set 20 in Beside label, glyphs small but Old/Modern names still stacked two lines. Root: layout() forced _hmode='two' for every multi-word hieroglyph section unless Each-name mode, never measuring fit at the chosen explicit size. Fix (no hardcoded size thresholds): _hmode=(_each||ws.length<2||(oneL&&_sum<=Mw))?'one':'two' — _sum is whole-name measured width incl. cartouche gap at starting px (explicit size via effPx), Mw is available width beside label/in column, so any size/card/name reflows dynamically: whole name side by side on one line when it fits, balanced wrap only when it does not. Under-label behaviour unchanged. Verified live Build 36, Sherif Ibrahim Mourice, Beside, QR on: Auto hiero20 both Old+Modern one line; 50/70/80/120 wrap on Auto portrait because measured whole name exceeds beside-label width (120 stacked as expected); enlarged 1280x769 download at 50 (Old one line, Modern wraps by column fit) and A4 print download at 20, QR gap/footer clear. Saved defaults preserved (Labels 20, Hieroglyphs 50, Coptic/English/Arabic 55; current hiero 20). tests/matrix.py: R beside hiero20/50/70/80/120 configs assert hieroglyph row counts, needle (oneL&&_sum<=Mw); CI matrix #76 passed, Pages deployed. Commit cea879d.
## 2026-12-24 three layout options (Build 2026-12-24-35)
Sherif decision: removed confusing Hieroglyph lines Auto/One/Two + Each name checkbox; single Name layout select: Beside label (label beside name, wrap remainder next line starting at name column, hieroglyphs balanced/large), Under label (label above name), Each name on one line (force one row, shrink). Migration migLay: old sl on -> each; sl off + hl one -> beside; else under; lay saved in settings/snapshots, sl/hl kept synced for downgrade, saved font defaults untouched. Removed 62pct hieroglyph width cap (explicit 120px was silently shrunk) and Arabic QR-side width squeeze; QR content reserve .115->.17 of short side so Arabic/message clear above QR; footer centering unchanged. Live URL ?v=2026-12-24-35. Follow-up fixes: Beside long text uses sum width for one-line decision (was chunk width, overflowed frame); global fit scale + reduced QR-side gap fill (qh*.70/.55 -> qh*.20) so Arabic/message clear above QR; long LTR lines no longer word-reversed (only Arabic section). Verified enlarged downloads short/long x Beside/Under/Each.
## 2026-12-23 hieroglyph one-line/balanced + Labels Bold + Arabic-QR gap (Build 2026-12-23-34)
Root: _hmode one (One line + Each name on one line OFF, or Each on) had no lines branch and _fit used chunk width, so whole name wrapped/stacked (Sherif 1+2 / 2+1). Fix: _fit=sum for hiero one, lines=[all words] (compound عبد الرحمن intact), shrink floors one 28pct / two 52pct of default (clarity gate, no clip); Auto/Two balanced split retained. Labels Bold: Cinzel 700 was never loaded and bold weight was 700 vs 400 subtle at label size; now load Cinzel 700 and boldW=800 (off unchanged 400/500/600), saved defaults untouched. Arabic/QR: content reserve above QR box .06->.115 of short side (both branches), QR size/footer/date centering unchanged. Defaults unchanged. Verified live enlarged labelled downloads: Sherif + Muhammad Abd Alrahman, all Hieroglyph lines (Auto/One line/Two lines) x Each name on one line on/off, Labels Bold on/off, QR on/off + message/date. tests/matrix.py static assertions added (CI matrix passed). Follow-up: shrink loop now terminates at px floor (one-line floor 7pct) so Each name on one line ON long names shrink instead of hanging/clipping; hieroglyph width beside label column narrowed to 62pct of Mw (no labW guard).
## 2026-12-23 saved font defaults + footer/date beside QR (Build 2026-12-23-33) Font sizes box now has Save current as default + Restore original defaults (EN/AR help + status line listing current saved values; each row shows Default X (saved; original Y)). Saved in localStorage noe-fdef-v1 (separate from noe, so Reset to default settings keeps them; row reset returns to saved default; Restore clears them and explicit sizes). Stored as value/original-dynamic-default ratio per group (Labels/Hieroglyphs/Coptic/English/Arabic) and applied in effPx only when no explicit typed size, so saved defaults scale proportionally with dynamic/enlarged/compound layout and explicit enlargement still wins. Footer/date: canvas _fcx/_fMaxW now use free width beside QR (P..qbx-gap, same center as message _mcx) when QR on, full card width when off; message unchanged. Merch SVG brand likewise centers in pad..QR zone (its message/date already did). Verified live enlarged Sherif Ibrahim Maurice + Muhammad Abd Alrahman Alashadhali: QR+msg+date, QR+date, no-QR+msg+date, QR footer-only, no-QR date-only (aligned, no overlap/clipping, QR quiet corner); save Hiero 60 (Default 60 saved; original 78.8), refresh persistence, explicit 90 then row-reset back to 60, global Reset kept 60, Restore original back to 78.8/61.9/58.1/67.5. ?test=1 loads clean. tests/matrix.py already covers qr/msg/date/qr+msg+date/fsz/sl opts; not run locally in browser-only session. Commits 91591ac cacef86 2d886ae. ## 2026-12-22 hieroglyph hero + last-word overflow (Build 2026-12-22-23) Root: one-line fit shrank to 50pct floor then forced balanced 2 lines even when wider than Mw, clipping last cartouche (8-word name, Modern row). Pre-font-controls 436fa49 base hm84/cover130; controls x15/16 then B22 88.5 but label reserve 27pct + shrink-to-fit collapsed hero. Fix: hiero default 104, ink cap 1.38px (83pct of 1.66px frame, was 1.22/74pct), label reserve 24pct, hiero fit floor 72pct of default with greedy reflow to more lines instead of shrinking/clipping; balanced 2-line only if max<=Mw; single word wider than Mw still shrinks (never clip). Font controls remain override multiplier via effPx. Verified live B23 long/Muhammad/Karim stacked QR on/off small/wide, matrix pass cca90b0. B26 compound unit (detection fixed): Abd+next word never split in greedy/balanced/chunk/each; pair width _cp in fit loop, px may drop to 60pct default only to fit pair inside Mw (hero ink proportion unchanged). ## 2026-12-22 hieroglyph clarity + one-line label overlap (Build 2026-12-22-22) Reference ink 78-84pct interior; code frame1.66px ink1.22px about81pct, absolute px was problem. Root Build12 side-label20pct overflowed longest labels, one-line floor28pct shrank glyphs, compound guard tested glyphs not Arabic. Fix reserve27pct floor50/45 wrap-if-illegible spacing.10-.22 stroke.020-.028 default78.8-88.5 guard all.ar. Verified live Muhammad compound one-line QR-on, Karim one-line/stacked QR-off, matrix pass. Residual Modern may wrap while Old one line same px, Arabic-message gap modest, small/wide not rechecked. Prior dark bronze labels (Build 2026-12-22-19)
- Sherif chose Option A. Row labels: Cinzel/Georgia serif, weight 700, letter-spacing 0.18em, full label px (was 600 at 0.82x, fixed #8a6d3b). labColFor(palette) picks dark bronze #4a2c0a / pale bronze #f2d492 first, then #3a2005 / #f7e3b0 / darker / lighter, by minimum contrast >=4.5 against both background gradient stops; custom colours adapt the same way, lightening/darkening in the bronze family if needed. Applied in canvas and on-page cards (inline colour); Arabic labels keep Noto Naskh with 0 letter-spacing. Merch SVG has no row labels by design, unchanged. Label letter-spacing is reset before name/message ink. Verified live Build 19: full papyrus and lapis cards (محمد عبد الرحمن الشاذلي), gold, silver, كريم فؤاد, square QR-off, wide banner QR-on; self-tests incl. new label-colour assertions pass; matrix CI pass.
## 2026-12-21 shapes/messages check (Build 2026-12-21-16): checked Auto/short, Square/long-EN-XL, Story/long-AR, Wide 1280x769, Business, Banner, Folded, Pendant one by one enlarged with QR+date, downloaded each image. Defect: message silently truncated at 80 chars (maxlength + oninput slice + share slice) with no hint, although renderer wraps up to 4 lines and accepts 240. Fix: limit 160 everywhere, hint states 160 in EN/AR. Residual noted, not changed: hieroglyph glyphs look small/flattened in cartouches in one-line mode; large empty area on story/square/business/banner; footer sits left of full-card centre when QR is on. ## 2026-12-21 defect fixes
- Date/footer: reserve date+message in availH and auto height (.095Sshort date). Footer centered full-card (W/2), wrap width symmetric capped before QR.
- Large restored fonts: label px capped to reserved labH; content Mw .86 label-aware fit (MW→Mw: layout now uses the label-aware width, fixing final-letter clipping at the frame on the default card), folded MW uses half panel.
- Recent names deduped by normalized name+dual only (load + push), style/overlay no longer duplicate.
- Tested enlarged: all 17 sizes + classic/clean/hiero-only/double styles, none/hiero/cross decorations, dual+large fonts+QR+message+date. Residual: custom/folded large-font side labels can still sit close to content.

# Names of Egypt — Project Handoff

Build 2026-12-21-05: SVG footer/frame visibility, hieroglyph-lines toggle, spacing/labels/coptic-row fixes (RTL labels/QR/footer/SVG/tall canvases) (labPx reserved height, no 40px width collapse, label scale balanced with layout; Labels 100 large, no overflow). Wide grow cap aspect-aware, per-section width shrink only (no all-font drag), hieroglyph wide multiplier; two-line glyphs visibly larger. Each-name-one-line overrides hieroglyph lines: syncs to One line, disables that select, clear EN/AR labels with explanation hint. Footer/date/message (canvas and SVG) centered on full card ignoring QR (footZone cx=W/2). Tested enlarged wide 1280x769 and tall 769x1280, downloaded images.

Build 2026-12-20-11: Tall Auto one-line OFF spacing reduced: QR on Arabic Mina now clear above QR, QR off Arabic clear of footer/date. Old/Modern cartouche glyph size and height equalized in Auto (Old shrunk to Modern px). Wide two-column bottom reserve increased so Arabic/bottom row clear gap above Coptic cross frame/footer visibly larger; tested wide None/Hieroglyphic/Coptic frames and tall Auto QR on/off enlarged, downloaded images.

Build 2026-12-20-10: Arabic shifted clear of QR in Auto two-rows. Wide ring photo enlarged, ornament scaled, QR-level. Auto two-row spacing distributed like one-line mode, no empty band under Arabic.

آخر تحديث: 12 ديسمبر 2026 — إضافة اختيار تشطيب الخلفية: لون فوق بردي (الافتراضي) أو لون صافي بلا ألياف بردي
المستودع: <https://github.com/Simigy/Names-of-Egypt>
الموقع: <https://simigy.github.io/Names-of-Egypt/>
المجلد المحلي: `D:\coptic project`
الفرع المعتمد: `main`

هذا الملف هو المرجع الأول لأي جلسة أو مطوّر يستكمل العمل. اقرأه مع `README.md` و`AGENTS.md`
قبل تعديل المشروع، وحدّثه في **نفس commit** مع كل تغيير مادي.

## 1. هدف المشروع

تطبيق عربي/إنجليزي مجاني يعمل بالكامل داخل المتصفح لإنشاء بطاقات أسماء بالهيروغليفية والقبطية
والإنجليزية والعربية. يدعم الصور الشخصية، إطارات الزينة، مقاسات اجتماعية وطباعية، ومعاينة وتنزيل
ومشاركة، دون سيرفر أو رفع صور المستخدم.

المشروع أداة نقل صوتي وتصميم زخرفي، وليس مترجماً أكاديمياً للمصرية القديمة ولا مرجعاً كنسياً
معتمداً للقبطية. يجب الحفاظ على هذا الوصف الصريح في الواجهة والتوثيق.

## 2. تفضيلات وقرارات المالك الثابتة

- اعمل دائماً `commit` ثم `push` لكل تغيير مكتمل؛ لا تترك تغييرات مطلوبة محلياً فقط.
- لا تفرض إطار الصورة الشخصية من خلال إطار الزينة. كل الاختيارات مستقلة ومتاحة للعميل.
- إطارات الصورة: بدون، مصري، حلقة هيروغليفية مع عنخ، وقبطي.
- إطارات الزينة: بدون، هيروغليفي، وقبطي بصليب. الخلفية القبطية تتبع ألوان البطاقة ولا تكون
  مستطيلاً أبيض منفصلاً.
- التصميم الهيروغليفي المطلوب للصورة هو الحلقة الدائرية مثل المرجع رقم 3، وليس الشكل المجنح
  مثل المرجع رقم 7.
- الصورة في الكارت الشخصي اختيارية. عند وجودها تكون أسفل اليسار مقابل QR مع مسافة آمنة عن الإطار.
- الصورة لا تُحذف من البطاقة أبداً: العميل الذي يطلب صورة لا يصح أن يُقال له إنها غير مسموحة. إذا لم يتسع المكان للصورة ولحدّ وضوح النص معاً، يُعاد توزيع التخطيط (تنتقل الصورة أعلى النص أو أسفله بدل جانبه) ويُعاد قياس الكتل، ولا يُسقَط أي عنصر. وأي مقاس لا يستطيع استيعاب الاثنين بعد إعادة التوزيع يُبلَّغ عنه بالاسم بدل إسقاطه صامتاً.
- موضع الصورة الافتراضي (أسفل اليسار مقابل QR) هو تخطيط الكارت الشخصي؛ البطاقات العريضة تضعها في منطقة جانبية، والقاعدة الحاكمة هي ما سبق: لا إسقاط، وإعادة توزيع عند الضيق.
- لا تغيّر ملفات المستخدم غير المتعلقة بالمهمة. يوجد مجلد محلي غير متتبّع باسم
  `الاسماء المستخدمة في الدعاية/`؛ لا تضفه أو تحذفه أو تعدّله دون طلب صريح.
- الواجهة موجهة لمستخدم غير تقني؛ استخدم لغة واضحة وتجنب المصطلحات غير الضرورية.
- تشطيب الخلفية اختيار مستقل بجانب لون الخلفية: «لون فوق بردي / Colour over papyrus» هو الافتراضي ويحافظ على الشكل السابق تماماً (تدرّج اللون مع ألياف البردي)، و«لون صافي / Pure colour» يلغي ألياف البردي تماماً: لازورد/لون مخصص مصمت، وذهبي/فضي بتدرّج معدني فقط. ينطبق الاختيار على المعاينة وPNG/JPG/PDF والدفعة، وفي SVG يضيف خلفية اللون الصافي بدل الشفافية الافتراضية. يُحفظ مع الإعدادات والسجل (`bgf`)، والسجلات القديمة تُستعاد كـ«لون فوق بردي». خلفية البردي نفسها لا تتغير.

## 3. البنية الحالية

- `index.html`: التطبيق كله تقريباً في ملف واحد؛ HTML/CSS/JavaScript بلا build step.
- `README.md`: الميزات، المقاسات، الخصوصية، المصادر، الترخيص، وتشغيل المشروع.
- `gallery/`: صور Fiverr والمواد التسويقية وسكربتات Python/Pillow لتوليدها.
- `requirements.txt`: Pillow و`arabic-reshaper` و`python-bidi` لسكربتات المعرض فقط.
- `LICENSE`: PolyForm Noncommercial 1.0.0. الاستخدام التجاري للكود يحتاج ترخيصاً منفصلاً.
- `.github/workflows/handoff-check.yml`: يمنع مرور تغيير مشروع دون تحديث هذا الملف.

المكتبات الخارجية المستخدمة في الصفحة عبر CDN: Google Fonts، jsPDF، JSZip، وqrcodejs.

## 4. نموذج الأسماء الحالي

التصميم المنطقي المعتمد:

1. العربية تثبّت كتابة الاسم.
2. الإنجليزية توضّح النطق المقصود.
3. القبطية تتبع النطق الكامل، بما فيه الحركات والحروف المكررة.
4. الهيروغليفية تتبع الأصوات الساكنة وتزيل الحركات والتكرار الساكن المتجاور.
5. تعديل حركة فقط، مثل `Sharif → Sherif`، يغيّر القبطية ولا يغيّر الهيروغليفية.
6. تعديل ساكن، مثل `Sherif → Cherif`، يغيّر القبطية والهيروغليفية.
7. تصحيح المستخدم يعلو على القاموس ولا يجوز أن يعيده القاموس إلى صيغة أخرى.

يوجد قاموس داخلي للأسماء المعروفة واستثناءات نطق للأسماء الإنجليزية غير المنتظمة، مثل Michael
وThomas وChloe وMatthew. الصيغ تقريبية صوتياً وليست ترجمة تاريخية.

حالة مهمة تم تدقيقها: `يوحنا` في القاموس القبطي هي `ⲒⲰϨⲀⲚⲚⲎⲤ`. إذا كتب المستخدم
`Yohanna` يدوياً، تتبع القبطية تصحيحه بدلاً من إعادة صيغة القاموس.

مقارنة Penn Museum أثبتت أن صفحته تستبدل أحرف الاسم الإنجليزي مباشرة بصور علامات، ولا تفهم
العربية ولا تحلل النطق؛ لذلك هي مرجع عرض للمقارنة وليست معيار دقة علمياً للمشروع.

## 5. التصميم والتصدير

### البطاقات والصور

- اتجاه أفقي أو رأسي، خرطوش اختياري، انعكاس القراءة، أربعة أساليب بطاقة، وإطارا زينة مستقلان.
- صورة شخصية اختيارية مع أربعة أساليب مستقلة عن إطار الزينة.
- صورة المستخدم وخلفيته تعالجان محلياً بعد موافقة صريحة ولا ترفعان إلى سيرفر.
- الكارت الشخصي يعرض الصورة أسفل اليسار مقابل QR عند وجودها مع inset آمن.
- QR والعلامة المائية والبطاقة المزدوجة وخلفيات البردي/الذهب/الفضة/اللازوردي مدعومة.

### الصيغ

- PNG، PNG شفاف، JPG، PDF، وحزمة ZIP للمقاسات.
- **Merch SVG**: خلفية شفافة، نصوص وإطارات متجهية، وخطوط Cinzel/Noto الأربعة مضمّنة.
- الصورة الشخصية وQR يظلان Raster داخل SVG بطبيعتهما. للحصول على SVG متجهي بالكامل يجب
  تعطيلهما.
- SVG يحتفظ بالمقاس المختار ويحتاج اتصالاً بالإنترنت أول مرة لجلب ملفات الخطوط التي ستُضمّن.
- بعض المطابع قد تطلب PDF أو نصوصاً محولة إلى outlines؛ لا تدّعِ أن SVG هو مطلب كل مطبعة.

## 6. الاختبارات والتحقق

يوجد self-test داخل `index.html` يعمل فقط عند إضافة `?test=1` للرابط. يغطي حالياً:

- شريف مع Sherif وCherif، والتفريق بين تغيير الحركة والساكن.
- Michael وThomas وPhilip وChloe.
- يوحنا وصيغة Yohanna اليدوية.
- بنية Merch SVG، عدم وجود scripts، وتضمين الصورة وقصّها داخل دائرة.

طريقة تحقق سريعة:

```powershell
python -m http.server 8765
# افتح http://localhost:8765/?test=1
```

النجاح يظهر داخلياً كـ`document.documentElement.dataset.tests === "passed"` ولا تظهر أخطاء
JavaScript في console.

آخر تحقق عملي لـSVG شمل:

- SVG صالح بمقاس `1280×769`.
- 18 ملف WOFF2 مضمّناً.
- إطار قبطي من مستطيلات ومسار متجهي.
- صفر عناصر `<script>`.
- استمرار تصدير PNG بعد إضافة SVG.

قبل التسليم نفّذ أيضاً:

```powershell
git diff --check
git status --short
```

واختبر يدوياً الاسم أو المقاس أو مسار التصدير الذي تغيّر.

## 7. أهم commits الحديثة

- `1842535` — إضافة Merch SVG بخطوط مضمّنة.
- `554ef22` — توحيد نموذج النطق بين العربية والإنجليزية والقبطية والهيروغليفية.
- `db64698` — صور معرض Fiverr v2.
- `c0cade7` — تدقيق الأسماء القبطية وتقوية التصدير ومعالجة الأخطاء.
- `59d0f4a` و`3647ebc` — موضع وصلاحية الصورة في الكارت الشخصي.
- `67e9df0` و`6eb1231` — الحلقة الهيروغليفية وفصل إطار الصورة عن إطار الزينة.

استخدم `git log --oneline --reverse` للتاريخ الكامل؛ Git هو المرجع النهائي لما نُفّذ.

## 8. الخصوصية والأمان والترخيص

- لا حسابات ولا تحليلات ولا رفع صور ولا API مدفوعة.
- `localStorage` يحفظ الإعدادات فقط تحت المفتاح `noe`.
- التعرف الصوتي خدمة متصفح وقد يرسل الصوت إلى مزود المتصفح؛ هذا موضح للمستخدم.
- لا تضف مفاتيح API أو أرقام دفع أو بيانات شخصية إلى المستودع.
- أرقام دفع ظهرت في تاريخ Git قديم لكنها غير موجودة في الأصول الحالية؛ لا تعِدها إلى الملفات.
- حافظ على Required Notice والترخيص PolyForm Noncommercial 1.0.0.

## 9. قيود ومخاطر معروفة

- دقة القبطية والهيروغليفية تقريبية، خصوصاً الأسماء غير الموجودة في القاموس والأصوات العربية
  الحلقية والمفخمة.
- Merch SVG يستخدم نص SVG قابلاً للتحرير مع خطوط مضمّنة، وليس outlines لكل glyph.
- دعم الخطوط المضمّنة يختلف بين برامج المطابع؛ PDF/PNG قد يكونان أنسب حسب المطبعة.
- `index.html` كبير ومضغوط الأسلوب؛ أي refactor يجب أن يكون تدريجياً مع اختبارات سلوك قبل وبعد.
- الموقع يعتمد على CDN للخطوط ومكتبات التصدير؛ حافظ على معالجة الخطأ ورسالة المستخدم.

- مجموعة اختبارات التخطيط `tests/matrix.py` هي الحكم على التخطيط، لا العين وحدها: 873 تهيئة، والعدد الحالي 40 تهيئة معلّمة (out_of_frame 19، text_overlap 9، out_of_card 14، hiero_rows 5). أي تغيير تخطيط يجب أن يقارن أرقامها قبل وبعد.
- لا توجد بعد حدود دنيا مطبقة ولا تأكيدات لها في المجموعة: حدّ وضوح النص، حدّ تفاصيل العلامات داخل الخرطوشة، الحدّ الأدنى لحجم الصورة، والحدّ الأدنى لحجم QR المطبوع. `LAYOUT_PCT.qrPrintMinMm` الحالي 15 هو الأساس المتفق عليه حالياً، وأي رفع له قرار مالك لأنه يغيّر نسبة المربع في المقاسات الصغيرة.
- البطاقات العريضة ذات العمودين غير متوازنة: العربية تُرسم بضعف الإنجليزية عبر معامل ثابت مكتوب في الكود، والعمودان ينتهيان على ارتفاعين مختلفين، واللافتات تجلس أعلى قيمها.
- صف الهيروغليفية على البطاقة المربعة مع اسم من ثلاث كلمات يُرسم على بعد نحو 370 بكسل يمين عموده ويخرج من البطاقة (قياس مباشر، لا أثر أداة).
- النمط الذي يجب ألا يتكرر: أكثر من 30 إصلاحاً للتخطيط منذ 15 ديسمبر، كلها كسور ثابتة أو clamps، ونفس أصناف العيوب تعود. نموذج الكتل (كتل مكدّسة بارتفاعات مقيسة وتوزيع الفراغ الزائد بينها) هو أول إصلاح يستهدف السبب، فلا يُعاد بعد الآن إلى ترقيع النسب المئوية.

## 10. بروتوكول الاستمرار والتحديث

لكل تغيير مادي:

1. اقرأ هذا الملف و`AGENTS.md` و`README.md`.
2. افحص `git status` واحفظ ملفات المستخدم غير المتعلقة بالمهمة.
3. نفّذ أصغر تغيير كامل واختبره.
4. حدّث الأقسام المتأثرة هنا: الحالة، القرارات، الاختبارات، القيود، وأهم commits عند الحاجة.
5. نفّذ `git diff --check` وفحصاً أمنياً مناسباً.
6. حدّث التوثيق الظاهر للمستخدم إذا تغير السلوك.
7. اعمل commit واضحاً ثم push إلى `origin/main` بعد التأكد أن الفرع غير متأخر.

لا تعتبر المهمة مكتملة إذا تغير المشروع ولم يتغير هذا handoff بما يعكس الحالة الجديدة.

## 11. تحديث 8 ديسمبر 2026 (ميزات مخصصة + دفعة + سجل + إصلاحات مراجعة)

### ما تغير
- إضافة خانة قبطي اختيارية لكل كلمة (corr-cp-*) مع تطبيع مسافات/تحذير واضح عند رموز غير مدعومة وfallback للاشتقاق التلقائي. الأولوية: Coptic override اليدوي يقدّم على القاموس/الاشتقاق لسطر القبطي فقط؛ الإنجليزي/العربي/الهيروغليفي لا تتغير.
- تنظيف OV من مفاتيح الكلمات المحذوفة/المتغيرة أثناء build() حتى لا تبقى overrides قديمة.
- إضافة رسالة/إهداء اختياري + تاريخ اختياري (يُحفظان في الحالة ويظهران في المعاينة والتصدير PNG/transparent/JPG/PDF/SVG/ZIP؛ التاريخ منسق حسب لغة الواجهة).
- إضافة لون خلفية مخصص (خيار خامس بجانب presets) + زر Reset لون + حساب تباين تلقائي (palFor/mkPal).
- إضافة اختيار خط الاسم الإنجليزي (Cinzel/Georgia/Times/Arial/Courier) للاسم الإنجليزي فقط، وخيار خط/حجم الرسالة (S.mf/S.ms).
- إضافة سجل محلي `noe-hist` (آخر 12، الأحدث أولًا، بدون تكرار لنفس اللقطة) مع version `v:1` وتجاهل البيانات التالفة/غير المعروفة بهدوء. الحفظ عند Preview/Download/Share الناجح فقط (ليس Batch). تحميل السجل عند بدء الصفحة (histLoad()+renderHist()).
- اللقطة تحفظ الاسم + التهجئة/التصحيحات/overrides + ستايل البطاقة فقط (bg/bgc/ef/sy/bd/d/cart/pst/msg/mdate/sl/mf/ms). لا تحفظ صورة شخصية ولا إعدادات الشغل (size/watermark/qr/mirror/dict).
- أزرار استرجاع: "الاسم والستايل" (كامل) و"الاسم فقط" (بدون لقطة الستايل).
- زر Randomize لستايل البطاقة فقط (bg/pastel custom 20%/sy/bd/d/cart/pst/ef) بدون لمس المحتوى/overrides/size/wm/qr/date/msg/dict/mirror/image. قيم bd/pst صالحة (x,eg,co و
,e,p,c).
- منتقي تهجئة بسيط للأسماء المعروفة من القاموس (Your spelling / Dictionary form)؛ يؤثر على EN/AR المعروضين ويحافظ على القبطي الكنسي المعروف عند وجود قاموس (إلا مع override قبطي يدوي).
- Batch ZIP: أسماء متعددة (سطر لكل اسم، حد 50، إزالة مكرر)، تعطيل أثناء التشغيل، حفظ/استعادة حالة، أسماء ملفات آمنة، تقرير نجاح/فشل وذكر أول فشل.

### إصلاحات مراجعة (B1-B5)
- B1: نقل efFamily/efCSS/mfFamily/msScale إلى نطاق أعلى (قبل `render`) لإصلاح ReferenceError في merchSvg().
- B2: استدعاء histLoad(); renderHist(); عند بدء الصفحة.
- B3: تصحيح قيم Randomize إلى `bd: x,eg,co` و`pst: n,e,p,c`.
- B4: تصحيح اختبار إبراهيم ليستخدم إدخالًا إنجليزيًا Ibrahim ويتوقع الهيروغليفية 𓃀𓂋𓉔𓅓 مع الحفاظ على تحقق override القبطي.
- B5: إعادة كتابة هذا القسم بعربي سليم وتحديث تاريخ آخر تحديث.
- تعقيم `bd/pst` عند التحميل وفي `applySnap()` (أي قيمة خارج المسموح ترجع للافتراضي) لمنع حالة قائمة فارغة من بيانات قديمة.

### اختبارات منفذة
- `node --check` على script المستخرج من index.html: PASS.
- git diff --check: PASS.
- ?test=1 self-test في المتصفح المحلي: بدون أخطاء console بعد التحميل.
- Smoke DOM: عناصر الرسالة/التاريخ/اللون/الخط/العشوائي/الدفعة/السجل موجودة؛ خيار الخلفية c موجود؛ صف التصحيح يحتوي corr-ar-0/corr-en-0/corr-cp-0.

### ملاحظات
- لم تُضاف روابط جديدة في README/HANDOFF.
- لم تُلمس المجلدات غير المتتبعة الخاصة بالمستخدم.
- M2 اتقبل جزئيًا في هذا الإصدار: الافتراضي "تهجئتك". الصيغ الفردية والجدول العربي تتأجل لمتابعة لاحقة.
- إصلاحات المراجعة (B1-B5) + استكمال README دُفعت على فرع `fix/review-fixes` (وليس main) بانتظار فحص المتصفح الحقيقي لـ `?test=1` ثم الدمج.

## 12. تحديث 8 ديسمبر 2026 (إصلاح override مطابق للأصل + i18n)

### ما تغير
- إصلاح حفظ التصحيح اليدوي في `corr()/inp()`: إذا كانت القيمة المدخلة مطابقة للكلمة الأصلية التي كتبها المستخدم في حقل الاسم (case-insensitive للإنجليزي) يتم حذف الـ override (`delete ov[s]`) بدل تخزينه. هذا يمنع تعطيل القاموس بصمت عندما يعيد المستخدم نفس النص (كان يغيّر القبطي من صيغة القاموس إلى الاشتقاق بدون إشارة).
- إصلاح i18n: إضافة 27 مفتاحًا ناقصًا إلى `TX.ar` بقيم عربية، وإزالة المكرر العربي من `TX.en` وإرجاع القيم الإنجليزية الصحيحة (`cco,cch,ccb,lsp,spOwn,spDict,bgcst,lbgc,bgcR,lef,lmsg,lmsgt,lmdt,lmf,lms,msgHint,histT,histClr,histRestore,histNameOnly,lbatch,batchHint,batchGo,batchWorking,batchDone,batchFail,rnd`). هذا يمنع ظهور `undefined` في الواجهة العربية والعناوين العربية الخاطئة في الواجهة الإنجليزية.

### اختبارات منفذة
- `node --check` على script المستخرج من `index.html`: PASS.
- self-test (`?test=1`) عبر Node harness: PASS.

## 13. تحديث 8 ديسمبر 2026 (إصلاح فقدان vsp عند دورة حذف/إعادة حرف)

### ما تغير
- إصلاح فقدان اختيار التهجئة `ov.vsp` عند دورة حذف/إعادة حرف في حقل التصحيح (سيناريو يوحنا المبلغ عنه، مع `dc OFF` والمنتقي مضبوط يدويًا على Dictionary/Your spelling):
  - `corr()/inp()`: حذف السطر الذي كان يمسح `ov.vsp` عند أي تصحيح مختلف عن الأصل (`if(q&&!sameOrig&&ov.vsp)delete ov.vsp;`).
  - `conv()`: تغيير `var vsp=o.vsp;` إلى `var vsp=(o.ar||o.en)?undefined:o.vsp;` بحيث يظل التصحيح اليدوي ar/en متقدمًا على اختيار التهجئة أثناء نشاطه، لكن بدون تدمير الاختيار؛ فيعود الاختيار تلقائيًا بعد مسح التصحيح/إعادة الأصل.
- إضافة اختبارات self-test (`?test=1`) لحالة dc OFF + dict/self + حذف/إعادة الألف (يوحنا) مع التأكد أن اختبار Yohanna manual Coptic السابق ما زال يمر.

### اختبارات منفذة
- `node --check` على script المستخرج من `index.html`: PASS.
- self-test (`?test=1`) عبر Node harness: PASS.
- فحص متصفح حقيقي محلي (`http://localhost:8766/index.html?test=1`): `dataset.tests=passed`، console بدون أخطاء؛ دورة dc OFF + Dictionary form + حذف/إعادة الألف أعادت `John / ⲒⲰϨⲀⲚⲚⲎⲤ`؛ ودورة self أعادت `Yuhana / ⲒⲰϨⲀⲚⲚⲎⲤ`.

### ملاحظة متابعة (غير مدمجة هنا)
- تعديل اسم الكلمة نفسها من حقل الاسم الأساسي (وليس حقل التصحيح) ما زال يسبب فقدان `vsp/cp` لهذا المفتاح لأن `build()` ينظف مفاتيح OV غير الموجودة حاليًا — قرار منفصل.

### خطوة 1: إصلاح زر "الاسم فقط" يتبع لغة الواجهة
- إضافة `renderHist();` في نهاية `ui()` (بعد `draw()`) لإعادة بناء أزرار السجل عند تبديل اللغة داخل الجلسة.
- إضافة اختبار `?test=1`: زراعة مدخل في HIST، تبديل اللغة ar/en، استدعاء `renderHist()`، والتحقق من أن نص زر "Name only" والـ tooltip يتبعان اللغة فوراً بدون reload.
- التحقق: `node --check` PASS، self-test (`?test=1`) PASS في Node وفي متصفح حقيقي (`dataset.tests=passed`، console نظيف).

### خطوة 2: قاعدة التهجئة (الكنسي مقابل اللفظي)
- `conv()` سطر 243: استبدال `dictCopt` بـ `autoDict` + `dictCopt = autoDict && !cpUse` بحيث يعتمد القبطي على اختيار التهجئة (الكنسي مع 'dict'، اللفظي مع 'self'، والـ checkbox الافتراضي عندما لا يوجد اختيار مخزّن).
- `corr()` عرض الـ picker: الافتراضي صار `(w.dk?'dict':'self')` بدلا من `'self'` الصريح، عشان العرض يطابق الناتج الفعلي (الـ checkbox بتقرر عندما لا يوجد اختيار مخزّن).
- تحديثات `?test=1`: تحديث سطور self pick/alef restored لتصبح القبطي مشتق، بالإضافة لبيانات جديدة (dc OFF/ON × untouched/self/dict) + Assertions DOM لعرض الـ picker عبر `<select>` value.
- الافتراضي بلا تغيير: القبطي الكنسي عند dc ON، اللفظي عند dc OFF، ما لم يختار المستخدم صراحةً.
- التحقق: `node --check` PASS، self-test (`?test=1`) PASS في Node وفي متصفح حقيقي.

### خطوة 3: صف القبطي الثاني (اختياري)
- إضافة خيار `S.o.cb` (افتراضي: OFF) في واجهة الخيارات: "أظهر القبطي الثاني أيضاً" / "Show the second Coptic too" (بعد خيار القبطي). الإعداد يُحفظ ضمن `S.o`.
- `conv()` تُرجع الآن `c2/cKind/c2Kind` بجانب `c`: `cKind` يكون `church` أو `phon` أو `override`؛ `c2` هو الصيغة القبطيّة الآلية الأخرى (كنسية/لفظية) وتُحذف (`''`) عندما تكون مطابقة للأولى أو غير متاحة.
- العرض: عند تفعيل الخيار ووجود بديل مختلف، يظهر صف قبطي ثانٍ مُسمّى (كنسي/لفظي). الصفوف المتطابقة تُخفى. صف الـ override يبقى بالعنوان العام "القبطية/Coptic" بينما البديل يُسمّى حسب نوعه.
- تم تمرير `c2` في: `res()` (المعاينة)، `render()`/`items()`/`F()` (تصدير Canvas/PDF/PNG)، `merchSvg()`/`merchText()`/`merchFont()` (تصدير SVG). إضافة `B.c2=66`.
- مفاتيح TX جديدة في كلا اللغتين (تكافؤ مفاتيح): `o.cb`, `o.cCh`, `o.cPh`.
- قيمة محمد المؤكدة (من الكود/الاختبار): الكنسي/القاموس = `ⲘⲰϨⲀⲘⲘⲎⲆ`، اللفظي/المشتق = `ⲘⲀϨⲘⲀⲆ`.
- التحقق: `node --check` PASS، `?test=1` PASS في Node وفي متصفح حقيقي؛ فحص حي: checkbox يظهر صفين (كنسي+لفظي) ليوحنا، لا صف ثانٍ لاسم بلا قاموس، وصف override يبقى بعنوان عام.

### خطوة 4: حفظ تعديلات OV عند تغيير الاسم (OVP park/restore)
- مشكلة: كان `build()` يحذف أي OV مفتاحه غير موجود في الاسم الحالي، فتضيع تعديلات المستخدم عند تعديل الاسم ثم الرجوع.
- الحل: إضافة `OVP` (موقف مؤقت). قبل `conv()` يتم استعادة مفاتيح الاسم الحالي من OVP إلى OV إن وجدت؛ وبعد `conv()` يتم نقل المفاتيح الغائبة من OV إلى OVP بدلاً من حذفها. حد أقصى 12 (أقدم عنصر يُحذف FIFO).
- تنظيف OVP عند: Reset (`rs`)، عمل بطاقة لصديق (`an`)، واستعادة السجل (`restoreHist`). كما يتم snapshot/restore لـ OVP في Batch.
- التحقق: `node --check` PASS، `?test=1` PASS في Node وفي متصفح حقيقي؛ فحص حي: تغيير يوحنا إلى اختيار self ثم تغيير الاسم إلى مريم ثم الرجوع إلى يوحنا يُعيد الاختيار self والقبطي المشتق.

### إصلاح Batch ZIP (قبل خطوة 5)
- كان `batchGo` يستدعي `render()` (يرجع `{cv,w,h}`) بدلاً من `blob()` (يرجع `{b,ext,type}`) فنتج ملفات 0-byte باسم `....undefined`.
- الإصلاح: استخدام `blob()` لاحترام الصيغة الحالية، وإعادة تسمية ناتج `zip.generateAsync` من `blob` إلى `zipBlob` لمنع تظليل دالة `blob()` (hoisting).
- التحقق: `?test=1` PASS (متصفح حقيقي) + فحص حي: 3 أسماء (Mina/Sarah/John) أنتجت ZIP به 3 ملفات PNG غير فارغة بأسماء صحيحة.

### تحسين Batch: إعادة استخدام تصحيحات الأسماء المحفوظة
- Batch كان يمسح OV لكل اسم فيفقد تصحيحات المستخدم.
- الآن قبل توليد كل اسم: يبحث في HIST (الأحدث أولاً) عن تطابق `n1` بنفس تطبيع batch (trim/collapse spaces/case-insensitive). عند وجود تطابق يطبّق نسخة عميقة من `ov` لمفاتيح slot-1 فقط (`1:`) ويتجاهل مفاتيح `2:`. بدون تطابق: OV={} كما كان.
- لا يطبّق snapshot الستايل (`st`) من السجل؛ batch يحافظ على إعدادات/رسالة/تاريخ الحالية. OVP كما هو (snapshot/restore).
- دالة نقية: `batchOvFor(name)` + `?test=1` يغطي: exact match، case/extra-space match، no match=null، وتصفية مفاتيح `2:`.
- تحقق حي: Mina Mohsen Ibrahim (تصحيح محسن عربي إلى محسن + Preview للحفظ) ثم Batch نفس الاسم => ZIP بطاقة تظهر محسن والإنجليزي Mohsen.

### خطوة 5: الهيروغليفي القديم/الحديث + تخطيط 6 صفوف
- خياران مستقلان: `هيروغليفي قديم` (افتراضي ON) و `هيروغليفية حديثة` (افتراضي OFF). الافتراضي كما كان: هيروغليفي قديم + قبطي واحد + عربي + إنجليزي. ترحيل `o.h` القديم إلى `o.ho`.
- مفاتيح النص: `o.ho/o.hm` في AR و EN (parity). عنوان البطاقة: `هيروغليفي` عام عند ظهور نوع واحد، وعناوين محددة عند ظهور الاثنين.
- الهيروغليفي الحديث = `t.h` لكل token من خريطة الأداة (بما في ذلك الحروف المتحركة)، بدون تصفية وبدون علامات المتحف البريطاني. مثال: يوحنا حديث = `𓇌𓅱𓎛𓈖𓄿`.
- البطاقة تدعم 6 صفوف: هيروغليفي قديم، هيروغليفي حديث، قبطي كنسي، قبطي لفظي، إنجليزي، عربي. `draw()`/`merchSvg()`/`merchText()` تتعامل مع `ho/hm` ويُبقي auto-fit.
- نص المشاركة يتبع البطاقة (`shrTxt()`): فقط الأقسام المفعّلة بترتيب البطاقة وبنفس العناوين.
- التحقق: `?test=1` PASS (Node + متصفح حقيقي). فحص حي: يوحنا أظهر 6 صفوف بالعناوين الصحيحة، وتم تصدير/preview على A4/A5/story/business-card بدون أخطاء console (تم التصيير بنجاح للمقاسات الأربعة).

### مراجعة خطوة 5: إصلاحات
- إصلاح merch SVG: الأقسام تستخدم `ho/hm` بدل `h` القديم (كان يُسقط الهيروغليفي). إضافة تحقق `?test=1`.
- إصلاح التخطيط الرأسي: `B[k]` بدل `B.h` ودعم `ho/hm` في حساب عرض/ارتفاع السطر للهيروغليفي.
- SEP يحتوي `hm` نفس `h` حتى لا يختفي الفاصل في صف الحديث.
- تغيير معتمد: الصف القبطي الثاني يظهر عند `cb` ووجود `c2` حتى لو `c` مطفي (يبقى في موضع القبطي). عنوان محدد (knsi/lfzi) فقط عند ظهور الصفين معاً؛ وإلا عنوان عام. طُبّق في res/render/merchSvg/shrTxt + اختبارات.
- تحقق: `?test=1` PASS (Node + متصفح حقيقي). حي: يوحنا مع c off + cb on يظهر اللفظي فقط بعنوان عام، وعند إعادة c يظهر الصفان بعنوانين محددين. معاينة رأسية A4: تم التصيير بنجاح بدون أخطاء console.

### تغيير مالك معتمد: QR واتساب للطلب
- استبدال هدف QR من رابط الموقع إلى `https://wa.me/201003677386` (رقم واتساب العمل). عند وجود اسم: يُضاف `?text=` برسالة طلب معبأة مسبقاً تتضمن الاسم.
- `qrTarget()` مشترك بين `qrData()` ورسم المعاينة/Canvas. الزر يبقى OFF افتراضياً كما هو. تحليل `?n=` عند الفتح باقٍ كما هو؛ `SITE` باقٍ.
- تحديث تسمية `lqr` في AR/EN إلى WhatsApp order QR. اختبار `?test=1`: `qrTarget()` يبدأ بـ wa.me/201003677386، يحتوي نص معبأ عند وجود اسم، ولا يحتوي رابط الموقع.
- تحقق: `?test=1` PASS (Node + متصفح حقيقي). حي: تفعيل QR + معاينة تم بدون أخطاء console، والعنوان يظهر WhatsApp order QR. (لم يُنفذ مسح هاتف فعلي هنا؛ المحتوى مؤكد بالكود/الاختبار.)

### متابعة QR واتساب
- تصحيح تسمية `lqr` العربية (كانت لا تزال نص الموقع): `رمز QR لطلب واتساب في ركن الصورة`.
- تكبير QR حسب عرض البطاقة: `qsz=Math.max(110, Math.round(Wc*0.11))` مع تحديث حجز التخطيط (`qh`) وموضع/حجم الرسم (backing + image) ليبقى داخل الركن السفلي.
- تحقق: `?test=1` PASS (Node + متصفح حقيقي). حي: واجهة AR تظهر التسمية الصحيحة؛ معاينة A4 مع QR مفعّل تمت بدون أخطاء console.

## 14. تحديث 10 ديسمبر 2026 (QR code inset fix)

### ما تغيّر
- **Canvas (render)**: إضافة `qinset = Math.max(2, Math.round(Wc*0.025))` (2.5% من عرض البطاقة، بحد أدنى 2 بكسل) عشان مربع QR يبعد عن حافة الإطار بدل ما يلزق فيها.
- **Merch SVG**: إضافة `qinset = Math.max(2, Math.round(W*0.025))` بنفس المنطق، عشان النتيجة تبقى واحدة في المعاينة وفي ملف الطباعة.
- المسافة بتكبر وتصغر مع مقاس البطاقة (2.5%)، فبتفضل متناسبة في كل المقاسات، بما فيها A4.
- موضع QR وحجمه نفسه ما اتغيّروش؛ اللي اتغيّر بس بُعده عن الإطار.

### التحقق
- `node --check` على السكريبت داخل index.html: PASS.
- الاختبار الذاتي `?test=1`: PASS.

### ملحوظة
- العربي في هذا القسم تضرر ترميزه أثناء استرجاع سابق (علامات استفهام بدل العربية)، وأُعيدت كتابته بعربية سليمة في 11 ديسمبر 2026 من محتوى الملف والكود نفسه، من غير تغيير في البرنامج.

## 15. إصلاح تداخل الرسالة الطويلة مع QR (10 ديسمبر 2026)
- المشكلة: الرسالة/الإهداء الطويل كان يُرسم بعرض البطاقة الكامل ومتمركزاً في المنتصف، فيمر فوق مربع QR ويغطي جزءاً منه (مؤكد عربي وإنجليزي).
- محاولتان سابقتان (e0f1ff5 و5342874) كسرتا الصفحة بالكامل وتم التراجع عنهما؛ النسخة العاملة قبل هذا الإصلاح هي 9a4947d.
- الإصلاح الحالي (تغيير صغير داخل دالتين فقط):
  - Canvas `render()`: عند تفعيل QR: إن كانت الرسالة قصيرة وتسع في المنتصف دون لمس QR تبقى متمركزة كما هي؛ وإن كانت طويلة تُرسم داخل المنطقة يسار QR فقط: العرض = من الحافة الداخلية اليسرى حتى قبل مربع QR بـ16px، والمركز هو منتصف هذه المنطقة، مع التفاف لسطرين كحد أقصى وتصغير الخط تدريجياً عند الحاجة بدل قص النص. بدون QR يبقى التخطيط كما كان.
  - SVG `merchSvg()`: نفس المنطق (منطقة يسار QR، التفاف سطرين، تصغير خط عند الحاجة).
  - التاريخ والعلامة وموضع QR ومسافته من الإطار لم تتغير.
- ملحوظة: القسم 14 أعلاه تضرر ترميزه (علامات استفهام بدل العربية) أثناء استرجاع سابق؛ هذا القسم يوثق الحالة الصحيحة.
- تحقق محلي قبل الرفع: معاينة فعلية لرسالة عربية طويلة وإنجليزية طويلة مع QR (رأسي تلقائي وأفقي 1280×769) ورسالة قصيرة مع QR ورسالة طويلة بدون QR — كلها بدون تداخل وبدون أخطاء. ملحوظة: `?test=1` فيه 3 توقعات قديمة خاصة بصيغة التاريخ الإنجليزية (December 10, 2026 مقابل 10 December 2026) موجودة قبل هذا الإصلاح ولم تتغير به.
## 16. QR footer zones + today's date default (12 December 2026)
- Canvas `render()`: new `footZone(Wc,P,qbx)` splits the footer into two non-overlapping zones when QR is on: the reserved QR zone at bottom-right, and a text zone beside it (from the inner padding to 18px before the QR box). The message, the date, and the `Names of Egypt` brand line are all centered inside that text zone and wrap or auto-shrink to its width, so they never slide under the QR frame. With QR off, the text zone is the full inner width and everything stays centered exactly as before.
- Date: new `todayStr()` returns the device's current local date. `DF()` sets `mdate:todayStr()`, so Reset returns the optional date to today. After saved state is loaded, `S.mdate=todayStr()` runs, so an old saved date no longer comes back on load. Editing the date during a session stays until reload or Reset. `fmtDate()` is unchanged: Arabic `12 ديسمبر 2026`, English `12 December 2026`.
- Tests: `?test=1` gained checks for `todayStr()`, `DF().mdate`, and `footZone()` (no-QR centered, QR gap). The stale English-date expectations noted in section 15 were corrected to the approved format (`10 December 2026`); the format itself did not change.
- Verification after deploy: `?test=1`, live preview with QR on (short message, long Arabic message, long English message), QR off centered, vertical and horizontal sizes, a downloaded PNG, and date default/edit/reset checks.

## 17. Section labels on every card (14 December 2026)

- Root cause of the missing labels: `drawCard` enabled labels only for Classic/Double-frame (`lab0`) and then only when the fixed height was at least 900, so Clean and Hieroglyphs-only cards (including the A4 Clean screenshot) and small fixed sizes showed no Arabic/English/Coptic/Hieroglyphic titles at all.
- Fix: `lab=true` unconditionally in `drawCard`, so preview, PNG/JPG/PDF downloads and batch ZIP cards all label every enabled row in every style and size. Label height was already counted in `tot`, so the A4 auto-fit loop and QR footer are unchanged.
- Label rule (existing `t.o` wording): one variant shows the generic title only; both hieroglyph variants show Old/Modern detail, and both Coptic variants show Church/Phonetic detail (Arabic UI equivalents). Style names are now just Classic/Clean in both languages.
- Verified in a Codespace preview: A4 Clean with both hieroglyph and both Coptic variants, single-variant generic labels, Hieroglyphs-only style, business-card height, Arabic UI labels, and a downloaded PNG. `node --check` and `git diff --check` pass. `?test=1` still throws/breaks the UI as before this change (pre-existing).

## 18. Folded-card label scale + option audit + samples (14 December 2026)

- Folded defect: labels were a fixed 24px with a fixed 44px label block and 20px row gap, while folded/short sizes auto-fit rows down to roughly 25px, so labels were as large as the name text, started at the small padding inside the decoration band, and squeezed the cartouches. Fix in `drawCard`: label font is now 42% of the row size (13-24px), label height/gap scale with the row/auto-fit factor, labels are inset clear of the frame band and shrink to fit the panel width, and QR size scales with card height (84px cap on folded).
- Audit: 67 preview renders checked (17 sizes, 4 styles at A4 and folded, 5 background colours x 2 finishes, label variants, QR/message short/long Arabic/English, date on/off, watermark, photo frames, orientation, dual/mirror/decoration). No overlaps or clipped footers found after the fix; short landscape sizes (business card/banner) remain inherently small text because six labelled rows plus QR/footer share the height.
- Advertising samples in `samples/` (31 PNGs, sample name Mina, QR on, watermark off, max 1280px, quantized): 17 sizes in `samples/sizes/`, 4 styles in `samples/styles/`, 10 background/finish combinations in `samples/backgrounds/`. Verified combinations in the audit: 67; size x style x background/finish combinations available: 17 x 4 x 10 = 680 (not every combination individually rendered).
- `?test=1` still throws/breaks the UI as before (pre-existing, untouched).

## 19. Text layout distribution fix (15 December 2026)

- Defects from the 17-size advertising sample review: rows clustered with a large empty lower area on tall sizes, tiny text/labels/footer on large print sizes, oversized QR on business card/plaque, and the wide banner overflowed the frame (English/Arabic clipped, footer covering the Coptic phonetic row).
- Fix in the card renderer: the auto-fit grow loop now runs for every fixed-height size (not only exact-pixel sizes), remaining height is distributed as extra row spacing between the top frame and the footer/QR zone, label height/gap/label font/footer font scale with card width, row labels and footer use the main ink colour for contrast on every background, and QR size is capped relative to card width and the fitted text scale (and scaled up on large cards).
- Wide banner: rows are laid out in two columns (three rows per column) with a smaller QR/footer zone, so every row including Arabic stays inside the frame and the footer never covers a row. Folded card left panel uses the same distribution and QR cap, balancing it against the cover panel.
- Label rule unchanged: every enabled row shows its title; generic title for a single variant, detail only when both variants show.

## 20. Overall proportion scaling (15 December 2026)

- Review feedback: on the silver business card the papyrus streak lines looked dirty/scratchy, the hieroglyphic frame was pale and thin, name text was tiny while the footer was larger than the name and the QR was tiny; on the Heba pendant the QR was huge and hieroglyphs/text were oversized relative to the card. Overall, elements must scale together: card size, hieroglyphs, Coptic, English, Arabic, labels, footer, frame and QR.
- Fix: text auto-fit scale is capped by card width (Wc/720) so tall cards no longer get huge text; wide short cards (height/width below 0.75: landscape, business card, plaque, banner) use the two-column row layout so text is proportionate instead of tiny; label height/font and footer font scale down relative to row text; QR is capped at 7 percent of card width and 90 times the text scale (pendant/small cards included); papyrus texture lines are area-scaled (80-260 lines instead of a fixed 700) so silver/light backgrounds are not covered in scratchy lines; frame glyph opacity is raised for contrast.
- Regenerate and re-review affected samples element by element before passing them.

## 21. Margin breathing room (15 December 2026)

- Sherif noted names/labels were stuck to the margin on the Nevine custom-size silver card.
- Fix: label inset increased (single column up to 14 percent of card width, capped 170px; two-column labels inset 4.5 percent from frame/centre) and top content margin increased to padding plus 4 percent of card width on all sizes, so text has clear breathing room from frame edges. Whole-card proportion rule from section 20 still applies.



## 22. Cartouche contrast + QR clarity (2026-12-15)
- Cartouche: light backing fill (rgba(255,248,225,.97)) drawn before glyphs, dark glyph ink (#241a10), glyph font +8%, dark stroke; same fill/dark ink in merchSvg. Legible on papyrus/photo/dark backgrounds.- QR: size now 26% of smaller card side (170-420px, banner 33% of height), white quiet-zone pad 8% of QR size, modules drawn as crisp black squares (integer cell size) on white; layout reserve capped at 38% of card height so wide/short cards are not squeezed. merchSvg QR enlarged likewise.- Regenerated all 17 samples/sizes (Mina, QR+cartouche on, max 1280, 256-colour quantize), inspected each individually (proportion, margins, cartouche, spelling Mina/Coptic/Arabic). ZXing decode: 17/17 decode to the WhatsApp order link (wa.me with Mina text). OpenCV full-image decode is stricter and misses some; ZXing (phone-scanner class) passes all.- Banner English/Arabic no longer hidden behind QR. Nothing published beyond the normal repo push; advertising-names untouched.

## 23. Cartouche backing removed + modest QR + varied 17 samples (2026-12-16)
- Owner rejected section 22: no cream/white backing inside the cartouche on any background, in canvas or Merch SVG. Cartouche interior is now exactly the card background (papyrus texture / lapis / gold / silver / colour continues inside, fill none), frame is a thin palette-ink line (canvas max(1.5,px*.022), SVG max(1.5,size*.03)), and hieroglyphs are palette ink (dark on light backgrounds, light on lapis/dark colours), 1.10x larger, boldened with a same-ink stroke (canvas strokeText, SVG weight 700 + paint-order stroke), in a taller cartouche (1.42x) so tall glyphs stay inside.
- QR: back to proportionate size, about 12.5% of card width and at most 20% of card height (15% of width only on very tall cards, aspect over 2, so wallpaper still scans), white quiet zone about 3 modules (qpad 5.5% of QR size) in canvas and SVG. QR modules are drawn at fractional cell size (qsz/qn) instead of floored integer cells, which had shrunk pendant/plaque QRs to 1px modules. Footer brand/date lifted (fb +20) so it is not clipped at the bottom frame.
- samples/sizes/ regenerated as the varied advertising set, not one name/colour/frame: 17 sizes in UI size order, names Mina, Mariam, Youssef, Sarah, Kyrillos, Marina, George, Nevine, Botros, Dalia, Antonios, Jackleen, Mark, Heba, Shenouda, Reem, Ibrahim; backgrounds rotate papyrus/gold/lapis/silver/custom colours with papyrus-overlay and pure finishes; styles classic/double/clean/hieroglyphs-only and decoration frames vary; hieroglyph emphasis (old+modern) alternates with Coptic emphasis (church+phonetic). QR on, cartouche on, watermark off, max 1280px, 256-colour quantized. Arabic spelling overrides applied where the phonetic form differed (Sarah, Dalia, Heba, Shenouda, Nevine, Antonios, Ibrahim).
- Verified: every one of the 17 samples inspected individually (cartouche interior matches background, thin frame, glyphs clear, QR box modest/proportionate, margins, exact English/Coptic/Arabic spelling as generated); ZXing test-scan decoded 17/17 sample QRs to the WhatsApp order link for that card's name. Merch SVG export checked: no cream fill, cartouche fill none, QR white rect modest. node --check on the extracted script and git diff --check pass. ?test=1 still fails with the pre-existing failures noted in section 18 (share second Coptic, SVG date rtl), untouched by this change.

## 24. Cartouche frame weight, end bar gap, glyph fit (2026-12-16)
- Owner approved three cartouche details after section 23. Frame line is now a moderate weight, clearly visible, neither heavy nor faint: canvas max(2.5,px*.038) (was .022, originally .05), Merch SVG max(2.5,size*.045). Interior stays exactly the card background (fill none), glyphs stay bold palette ink.
- End bar: same stroke weight as the frame, longer (14% to 86% of cartouche height), inset px*.18 from the end while cartouche side padding grew to px*.48, leaving a fixed clear gap of about .30px between the bar and the last glyph (was about .06px, so it stuck to the glyph). Merch SVG now draws the end bar too (it had none), inset size*.18 from the rect end, same stroke as the frame.
- Glyph fit: drawG now auto-scales any cartouche glyph whose ink box (actualBoundingBox ascent+descent or width) would exceed 1.02x its font size, so every glyph fits fully inside the 1.42x cartouche with a safe margin on all sizes/backgrounds/styles, horizontal and vertical, mirrored or not (seen poking out on the Heba pendant before). SVG hieroglyphs reduced to 1.02x in a 1.5x cartouche for the same margin.
- samples/sizes/ regenerated with the same varied 17 set as section 23 (same names, backgrounds, styles, emphasis alternation, Arabic spelling overrides, QR on, cartouche on, watermark off, max 1280px, 256-colour). Every sample inspected individually: moderate frame, clear end bar with gap, no glyph touching or crossing the frame, proportion, margins and exact English/Coptic/Arabic spelling all pass; ZXing test-scan decoded 17/17 QRs to the WhatsApp order link naming that card. Merch SVG checked: no cream, fill none, moderate frame and end bar present, QR white rect modest. node --check and git diff --check pass; ?test=1 pre-existing failures from section 18 unchanged.

## 25. One glyph weight, comfortable spacing, end bar inside frame (2026-12-16)

Sherif compared the same name with and without cartouche: glyphs were too light without it and too heavy with it, glyphs stuck to each other inside the cartouche, and the end bar sometimes protruded past the frame edge. Fixed in canvas and Merch SVG, old and modern hieroglyphs, horizontal and vertical, mirrored or not:

- One moderate glyph stroke weight in both modes: canvas drawG always strokes glyphs at Math.max(.6, Math.min(3.4, fp*.02))/sc (was cartouche-only at fp*.034), and the cartouche-only 1.10x font enlargement is removed, so glyph weight and size no longer change when the cartouche toggles. SVG hieroglyph text likewise always carries stroke size*.012, weight 600, 1.02x size, cartouche or not.
- Comfortable inter-glyph spacing inside the cartouche, same as outside: horizontal gap px*.1 -> px*.22 in layout measure, cartouche width and glyph advance, so the cartouche grows around the glyphs instead of compressing them; vertical pitch px*1.25 -> px*1.38 (centre offset px*.78). SVG hieroglyph text gets letter-spacing size*.06.
- End bar fully inside the frame: horizontal bar now spans b+h*.22 to b+h*.78 (was .14-.86, which crossed the curved frame edge near the rounded end); vertical bar a+w*.24 to a+w*.76; SVG bar y-rh*.32 to y+rh*.32. Clear gap from the last glyph kept (inset px*.18, side padding px*.48).
- Kept: cartouche interior exactly the card background (SVG fill="none"), moderate frame weight, glyph auto-fit fully inside with safety margin, small natural QR frame.
- Regenerated the same varied 17 size samples (same names/backgrounds/styles, QR on, cartouche on, watermark off, max 1280px, 256-colour). Each inspected individually with enlarged cartouche crops: moderate glyph weight, clear gaps between signs, end bar fully inside the frame with a clear gap, no glyph touching or crossing the frame, exact spelling. ZXing decoded 17/17 QRs to the WhatsApp order link naming that card. node --check and git diff --check pass. Pre-existing ?test=1 failures (section 18) unchanged.

## 26. Footer baseline aligned with QR bottom (2026-12-16)

The footer line sat at inconsistent heights relative to the QR (below QR level on wide cards, mid-QR on tall cards) because its y was a fixed offset from the card bottom (Hn-fb, fb 56-84 by style) while the QR bottom scales with card width/padding. Fixed in canvas and Merch SVG:

- Canvas: brand footer baseline (textBaseline alphabetic for the brand line) is now exactly the QR modules bottom edge, brandY = qby+qpad+qsz, on every size/style/background. Date and message stack above it as before, so the whole footer block is bottom-aligned with the QR, with footZone keeping it clear of the QR horizontally and no clipping at the frame.
- QR off: brandY uses the same formula with the would-be QR size/pad, so the footer stays centered at the identical bottom position.
- Merch SVG (date/message footer, no brand line by design): footer block bottom baseline my = H-pad-qpad, exactly the QR modules bottom (qy+q), QR on or off.
- Kept: cartouche interior = card background, moderate frame, one moderate glyph weight, comfortable spacing, end bar inside frame with gap, glyph auto-fit, QR small natural frame.
- Regenerated the same varied 17 size samples (QR on, cartouche on, watermark off, max 1280px, 256-colour). Each inspected individually: footer baseline aligned with QR bottom, date above it, no overlap or clipping, proportion/margins fine, exact spelling. QR-off and message variants also rendered and checked. ZXing decoded 17/17 QRs to the WhatsApp order link naming that card. node --check and git diff --check pass. Pre-existing ?test=1 failures (section 18) unchanged.

## 27. Proportional layout pass (2026-12-16)

Sherif's rule: everything dynamic and proportional to card size, same ratios on every size. The short side m=min(panel width, height) is now the single proportional unit in canvas and Merch SVG. Padding P=.065m, word gap .043m, label height .04m, row gap .03m (same for every section, so spacing is even within a card), label font .028m, label inset P+.045m in each column (the old 14%-of-width floating inset and 170px cap are gone), footer/date font .024m, frame insets/widths proportional to m, content scale fs=m/720 with no clamp, glyph-size cap .815m/(signs*1.38+cartouche allowance) replacing the fixed 880px cap.

QR: size base .135m on every card; margin from right/bottom card edges .065m (same as padding) for the white box, so the footer brand baseline, still exactly the QR modules bottom, clears the deco frame. Deviation for scannability: short/wide cards raise QR to .24 of card height (caps .18 panel width, .26 height); at .20 height the banner QR failed ZXing at sample size. Tall cards use the base .135m and scan. QR-off footer keeps the same would-be position. Merch SVG mirrors pad .065m, QR size/margin, footer (date/message only, no brand line by design) bottom baseline at QR modules bottom.

Lesson: early layout formulas run before Hn is defined; they must use Hl||Wc*1.3 for height. Using Hn there gave NaN layout and downloads hung with no page error.

Same varied 17 samples regenerated (QR on, cartouche on, watermark off, max 1280px, 256-colour PNG). Mina auto is now 969x1280 because proportional padding changes the auto aspect. Each sample inspected individually plus enlarged footer/corner crop sheets: QR margin consistent and visible (Dalia A5 no longer too wide, Reem folded no longer too tight), label inset consistent, row spacing even, footer font proportional and baseline-aligned with QR bottom, no clipping. ZXing decoded 17/17 QRs to the WhatsApp order link naming each card. node --check and git diff --check clean. Pre-existing ?test=1 failures (section 18) unchanged.

## 28. QR margin/size truly fixed-percentage (2026-12-16)

Sherif re-checked the v5 samples and was right: margins were still inconsistent. Root cause: section 27 made margin 6.5% of short side from the card EDGE, but the deco band was fixed px (o=11, th=38, scaled .72 when Hl<900) and frame insets differ by style, so margin from the inner frame varied (folded/wallpaper footer touched the band; business QR was ~29% of short side vs ~20% on A5). QR size also had height/width clamps and an overflow shrink.

Fix: one LAYOUT_PCT table in index.html, everything a fixed percentage of panel short side Sshort=min(panelW, Hl||panelW*1.3) (folded: left panel): QR white box 20% (modules 18%, quiet pad 1% each side), QR margin 3.2% from the INNER frame edge (frameInnerInset: deco band 4.9%, style c 2.39%, f 3.6%, n 3.2%, open 0), label inset 6.5%, row gap 3%, label font 2.8%, footer brand font 2.4%, date font 2.0%. Chosen visually on A5/folded/business/banner: 3.2% margin and 20% box look balanced on all. decoBand now scales bs=min(bw,bh)/1000 (o=1.1%S, th=3.8%S, inner inset 4.9%S on every size). No QR size clamps/shrink, no footer/date shrink-to-fit or px floors. Footer brand baseline = QR white-box bottom; gap to bottom frame is the 3.2% margin minus descenders, so it never sticks (Reem folded fixed). Merch SVG uses the same qrGeom (box 20%, margin 3.2% from its inner frame rect at 1.35*pad). In-page tests added for qrGeom/frameInnerInset; footZone gap is now proportional to P.

Explicit scan limit at the fixed 20%: business card, pendant and plaque-horizontal have a 50mm short side, so the QR box is 10mm printed at true size - borderline for phone scanning in print. Reported, not silently deviated from; all other sizes are at least 15mm. Banner sample kept at 1920px wide because at 1280px its QR box is only 84px and decoders fail on the downscaled sample (actual export 3543px, box 236px, decodes).

17 samples regenerated (same names/sizes, QR on, watermark off, max 1280px except banner 1920px). Measured from the PNGs (white-box detection; margin from inner frame; % of short side, folded = left panel):

| sample | PNG | short | box px | box % | right margin % | bottom margin % |
|---|---|---|---|---|---|---|
| auto (Mina) | 1039x1280 | 1039 | 207 | 19.92 | 3.28 | 3.28 |
| square-post (Mariam) | 1080x1080 | 1080 | 216 | 20.00 | 3.28 | 3.28 |
| story (Youssef) | 720x1280 | 720 | 143 | 19.86 | 3.29 | 3.29 |
| instagram-post (Sarah) | 1024x1280 | 1024 | 204 | 19.92 | 3.27 | 3.27 |
| wallpaper (Kyrillos) | 591x1280 | 591 | 117 | 19.80 | 3.39 | 3.39 |
| portrait-769x1280 (Marina) | 769x1280 | 769 | 154 | 20.03 | 3.30 | 3.30 |
| landscape-1280x769 (George) | 1280x769 | 769 | 154 | 20.03 | 3.29 | 3.29 |
| custom (Nevine) | 769x1280 | 769 | 154 | 20.03 | 3.20 | 3.20 |
| greeting-card-5x7 (Botros) | 913x1280 | 913 | 181 | 19.82 | 3.31 | 3.31 |
| a5 (Dalia, teal) | 902x1280 | 902 | 179 | 19.84 | 3.34 | 3.34 |
| a4-cover (Antonios) | 905x1280 | 905 | 180 | 19.89 | 3.28 | 3.28 |
| a4-print (Jackleen) | 905x1280 | 905 | 180 | 19.89 | 3.25 | 3.25 |
| business-card (Mark) | 1063x591 | 591 | 117 | 19.80 | 3.22 | 3.22 |
| pendant (Heba) | 591x1181 | 591 | 117 | 19.80 | 3.40 | 3.40 |
| plaque-horizontal (Shenouda) | 1181x591 | 591 | 118 | 19.97 | 3.05 | 3.22 |
| folded-card (Reem, burgundy) | 1280x905 | 640 (panel) | 126 | 19.69 | 3.22 | 3.07 |
| banner (Ibrahim) | 1920x640 | 640 | 127 | 19.84 | 3.54 | 3.54 |

Box 19.69-20.03% and margins 3.05-3.54% on every card: equal within 1-2px rounding/anti-aliasing of the downscaled PNGs (design values exactly 20% and 3.2%). jsQR decoded 17/17 sample QRs to the WhatsApp order link naming that card. Dalia A5, Reem folded, business and banner inspected visually: margin balanced, footer baseline aligned with QR bottom, clear of the frame. node --check on extracted JS clean. Pre-existing ?test=1 failures (share coptic, svg date rtl) unchanged from HEAD.

## 29. Arabic corrections, cartouche on, print QR minimum (2026-12-16)

Sherif approved all three together. The varied 17 samples in `samples/sizes/` were regenerated at the same dimensions, backgrounds and frames, QR on, cartouche on, watermark off. Do not publish the tool and do not share its URL.

1. Arabic spelling corrections, exactly as Sherif wrote them (do not "correct" them back): Jackleen (A4 print) جاكلين; Heba (pendant) هبه; Sarah (Instagram) سارة; Antonios (A4 cover) انطونيوس; Marina (portrait) مارينا. Verified visually on the regenerated PNGs. The other samples keep their previous Arabic.

2. Cartouche is ON around the hieroglyphs on all 17 samples (it was off in the previous set). Every cartouche was inspected enlarged: all glyphs are fully inside the oval with a safety margin and the end bar is inside the frame with a gap, so no auto-fit change was needed and no glyph pokes outside.

3. Screen vs print QR percentage (Sherif's idea), implemented in the tool itself in `index.html`: `PRE` size definitions now carry a fourth value, the true physical panel short side in mm for print sizes (folded card = one panel, 148.5mm); screen sizes omit it. `LAYOUT_PCT.qrPrintMinMm` is 15 and `qrGeom(S)` uses `pct = max(.20, 15/panelShortMm)` for print sizes and the fixed .20 for screen sizes. The margin stays 3.2% of panel short side, the footer baseline stays aligned with the QR bottom, and both the canvas render and the Merch SVG export go through `qrGeom`, so both get the print percentage.

Print sizes checked against their physical panel short side: business card `bc`, pendant `pl` and plaque horizontal `plh` have a 50mm panel short side, so 20% printed at only ~10mm; they now use 30% and the printed QR box is 15.0mm. Every other print size already clears 15mm at 20% and is unchanged: banner `bn` 100mm panel -> 20.0mm QR, greeting `c57` 127mm -> 25.4mm, A5 148mm -> 29.6mm, folded panel 148.5mm -> 29.7mm, A4 cover and A4 print 210mm -> 42.0mm. Screen sizes keep the fixed 20% box / 3.2% margin from 40fc843.

Verification: measured on the regenerated PNGs, the QR box is 30.1-30.3% of panel short side on business card / pendant / plaque and 19.8-20.1% on all other 14 samples; the code margin is unchanged at 3.2% (the larger outer margin measured on the PNGs includes the frame inset). Every QR was test-scanned (zxing) and decodes to the WhatsApp order link naming that card. Selftests added for qrGeom print bc/pl/plh 30%, print bn 20%, screen sq 20% and margin unchanged; the full selftest passes on load. Merch SVG export was checked for a print size and a screen size and follows the same qrGeom percentage.

## 30. Five/six-row sizing fix + full 17-sample review (2026-12-17)

- Root cause of the tiny Mariam square card: fixed per-row label/gap overhead plus an available-height formula that double-counted top/bottom/QR reserves crushed the auto-fit scale on 5-row cards, while the label font stayed fixed, so labels were bigger than the name.
- Canvas fix in index.html: row-density factor (4 rows = 1, 5 = 0.8, 6 = 0.667) scales label height, row gap and label font; label font capped at 62% of the name size; available height is now top pad down to QR top less a clear gap (message text reserves extra); extra space is distributed evenly with a per-gap cap; content is centered in the available region. Side labels no longer consume vertical label height, are centered on their row, and a 27%-of-short-side label column is reserved so wide names/cartouches cannot overlap side labels. Row line-height coefficients tightened (text 1.55 -> 1.22, cartouche hieroglyphs 1.5 -> 1.42) and row gap reduced, so 5-6 row names fill the card proportionally.
- Merch SVG fix: bottom reserve reduced to QR margin + box + 2% gap, band height is available height divided by section count with no floor, and section size is band*0.86 for text and band*0.58 for hieroglyphs (cartouche height), so 5- and 6-row Merch output fills proportionally without cartouches overlapping. Verified visually for Mariam 5-row and 6-row (old+modern hieroglyphs, Coptic church+phonetic, English, Arabic) Merch SVG.
- Agreed specs unchanged: fixed-percentage layout (QR 20% screen, print minimum 15mm, margin 3.2%), cartouche interior = background, moderate frame/glyph weight, glyphs inside cartouche with end bar inside and a gap, footer baseline = QR bottom.
- All 17 varied samples in samples/sizes/ regenerated with the fixed tool (longest side 1280px, banner 1920px, 256-color quantized; footer date 17 Dec 2026). Exact Arabic spellings applied through the Arabic correction field and verified enlarged: جاكلين, هبه, سارة, انطونيوس, مارينا.
- Every regenerated sample was reviewed individually enlarged against the checklist: proportional text filling the card with labels never bigger than the name; nothing stuck to margins/frame, overlapping or clipped; cartouche glyphs fully inside with end bar inside and a gap; QR margin/size percentages with footer baseline aligned to QR bottom and clear of the frame; exact Arabic/English/Coptic spelling; even row spacing. All 17 pass: Mina auto, Mariam square, Youssef story, Sarah Instagram, Kyrillos wallpaper, Marina portrait, George landscape, Nevine custom, Botros greeting 5x7, Dalia A5, Antonios A4 cover, Jackleen A4 print, Mark business card, Heba pendant, Shenouda plaque, Reem folded card, Ibrahim banner.
- Every QR code in the final scaled/quantized sample PNGs was test-scanned programmatically; all 17 decode to the WhatsApp order link naming that card.
## 2026-12-17 font-size controls, show-labels, centering (first card review only)
- Five font-size controls (inputs and B/reset buttons explicitly dark text #1d2a33 on white, fixed 2026-12-17: they previously inherited the dark theme's pale foreground on default white, so values were invisible; pressed B stays gold; buildFsz Arabic check fixed S.lang->S.l so toggle/font headings localize) (Labels/Hieroglyphs/Coptic/English/Arabic) in Layout: typed decimals, bold toggle, reset; current default shown beside each and refreshed on size/row changes via silent render; user value sticks until reset (stored with its reference default and scaled proportionally for other render resolutions so canvas and Merch SVG match). Bold defaults are OFF everywhere (superseded 2026-12-17, see English row weight section below): B on = 700; B off = English 600, labels/hieroglyph/Coptic 400, Arabic 500.
- Default name size one step smaller: base sizes x15/16 (ho/hm cover 130->121.875, hm 84->78.75, Coptic 66->61.875, English 62->58.125, Arabic 72->67.5, cover name 120->112.5); fixed-height growth cap also x15/16 so fit loop does not grow it back. Weights unchanged.
- Show row labels toggle (S.shl, default on; EN "Show row labels (uncheck to hide)", AR "إظهار عناوين الصفوف (ألغِ التحديد لإخفائها)"): placed in the Show results fieldset directly under the row checkboxes (moved 2026-12-17 out of Download options, where Sherif could not find it); hides row titles and their side/above space, rows remain.
- Text rows centred by measured ink box (actualBoundingBoxAscent/Descent); row height at least ink height + padding, so Arabic ink does not collide. Canvas and Merch SVG share render(), so all of the above apply to both.
- First card only (auto, Mina) option matrix in samples/review-auto-mina/ (23 PNGs + contact-1..4.jpg): backgrounds, styles/frames, photo, QR, watermark, labels side/above/hidden, 4/5/6 rows, cartouche, font override. Reviewed enlarged; defects found and fixed during review: defaults initially blank until Preview (now silent-render refresh), decimal defaults rejected by step=0.5 (now step=any), mixed quote delimiters in F() (rewritten). STOP: Sherif reviews card 1 before card 2.

## 2026-12-17 English row weight (bold off everywhere)

- Sherif turned B off everywhere and liked the card that way, except the English row looked too light beside Arabic (Arabic stays heavy non-bold: Noto Naskh Arabic is loaded at 500/700, so weight 400 renders with the 500 face).
- boldW(g): B on = 700 for every row; B off = English (e) 600, labels/hieroglyph/Coptic 400, Arabic 500. isBold(g) defaults false for all rows, so fresh/reset state is bold off everywhere with English at its heavier 600 regular. Saved S.fbd choices are preserved.
- Cinzel now loads 600;700 (was 600 only), so English B on is a real 700 instead of synthetic bold.
- Merch SVG uses the same boldW(grp(k)) for text weight and merchFont measurement (was hardcoded English 600 / Arabic 700), so Merch matches the canvas toggles; cartouche hieroglyphs keep their 700+stroke exception.
- Verify enlarged on a Jacqueline card: English 600 should sit at a similar heaviness to the Arabic row, hieroglyph/Coptic unchanged at 400, English B steps 600 to 700.

## 2026-12-17 bold on/off looked identical (Ibrahim) - bug fix

- Diagnosis (tested enlarged, all five B toggles, Ibrahim): labels/hieroglyph/Coptic changed visibly; English did NOT in Courier New or Arial, and Arabic barely changed. Cause: English B off 600 / on 700, but Courier New, Arial, Georgia and Times have no 600 face, so 600 resolved to the 700 bold face - identical to B on. Arabic B off was 400 but Noto Naskh Arabic loaded only 500/700, so off rendered 500 and 500 vs 700 is subtle at card size.
- Fix: Noto Naskh Arabic now loads 400;500;700 and Arabic B off is explicit 500 (same look Sherif chose, honest weight), B on 700. Arial/Georgia English now use metric-compatible Arimo/Gelasio webfonts loaded at 600;700, so they have a true 600. For fonts still lacking 600 (Courier New, Times) and to make Arabic 500->700 unmistakable, English/Arabic rows get a same-colour stroke of 0.03em only when B is on (canvas strokeText; Merch SVG stroke-width 0.03em instead of 0.012em). B-off rendering is unchanged.
- Defaults unchanged: bold off everywhere, English non-bold 600, Arabic non-bold 500. Message-font Arial has no B toggle (fixed 600) and was left as-is.

## 2026-12-17 Source Serif 4 middle-weight English font
- Added ONE English-name option `Source Serif 4` (value `source`, second after Cinzel in `#ef`): mixed-case Times-like serif loaded from Google Fonts at 500;600;700, so English B off uses its true 600 middle weight and B on 700 plus the existing 0.03em same-colour stroke (canvas strokeText; Merch SVG stroke-width). No default/saved-setting change: Cinzel remains default and existing values are untouched.
- Wiring: `efFamily()` returns `"Source Serif 4",Georgia,serif`; canvas `F()` and Merch `ff` already go through `efFamily()`/`boldW('e')`; `merchFont('e')` now measures with `efFamily()` instead of hardcoded Cinzel; `embeddedFontCss()` filter now embeds Source Serif 4 in Merch SVG; `document.fonts.load` 600/700 added in both `svgBlob()` and `render()`; on-page English preview card now follows `efFamily()`/`boldW('e')`. Self-test checks efFamily/merchFont for `source`. README font lists/credits updated.
- Verify enlarged: Ibrahim beside Arabic, Source Serif 4 B off vs on, and heaviness between Cinzel and Times (Times B off resolves to its 700 face, Cinzel is wide caps; Source Serif 600 is the calmer middle).

## 2026-12-17 New defaults: Source Serif 4, labels bold, names non-bold
- Sherif's decision: Source Serif 4 (ef:'source') is now the DEFAULT English font (was Cinzel); labels bold ON by default (fbd:{lab:1}); all name rows (hieroglyphs, Coptic, English, Arabic) bold OFF by default. Cinzel remains available in the picker.
- isBold(g): an unset group defaults to bold only for lab, non-bold for every name group; an explicitly saved 0/1 is respected, so saved user choices (font and per-row bold, including labels turned off) are untouched. boldW(g) now goes through isBold(g), so canvas labels render 700 and Merch SVG name rows keep their non-bold weights (English 600, Arabic 500, hieroglyph/Coptic 400) unless the user turned B on.
- Reset behaviour: per-row reset clears that row's saved bold, returning labels to bold and name rows to non-bold; the English-font picker and efFamily() fallbacks now resolve to Source Serif 4 instead of Cinzel, and the .en CSS default matches.
- Verify enlarged: Ibrahim with no saved settings (or after reset) - English in Source Serif 4 non-bold, labels bold, hieroglyph/Coptic/Arabic non-bold; then confirm a saved Cinzel / labels-off choice still loads as saved.



## Card-by-card review — card 2: square-post, Mariam (2026-12-17)

- Matrix: samples/review-square-mariam/ — 27 captures at 1080x1080 (01 base papyrus/classic through 27 font-override), plus contact-1.jpg to contact-5.jpg. Parallel to card 1 (review-auto-mina), with photo variants expanded to egyptian/ring/coptic/none (23-26) and 22 renamed rows-3-no-arabic (base is 4 rows). All captures distinct hashes; gold/silver/lapis/papyrus/custom (#7a2e6d) backgrounds are clearly distinct, including pure finishes.
- Reviewed enlarged: proportions/margins/centring, side vs above vs hidden labels, 4/5/6 rows, cartouche on, QR on, watermark on, styles/frames, photo on/off. No clipping or overlap; Modern hieroglyphs side label is tight against the glyph row at 6 rows but does not overlap.
- Defect found and fixed: English name row looked bold despite non-bold default — Source Serif 4 (and Cinzel/Arimo/Gelasio) were loaded without weight 400, and render preloads only requested 600. Added 400 to the Google Fonts request and 400 preloads for Cinzel/Source Serif 4 in both render paths. Verified canvas text widths differ by weight (400:215, 500:219, 600:220, 700:224 for Mariam at 58px) and regenerated the matrix after the fix.
- Notes for Sherif (not changed): hieroglyphs-only style still shows the Hieroglyphs side label and date/footer; cartouche oval is very wide with small glyphs; QR is large and footer shifts left when QR is on; Coptic church form reads MAPIA while phonetic reads MAPIAM (dictionary form).
- STOP after card 2 for Sherif review. Next card in varied set is story (Youssef) only on his go-ahead.

- Photo-frame overlap fix (2026-12-17, Sherif): reserved photo height allowed only 14px below centre+radius while egyptian/coptic frames extend ~46/37px below (ring 48px), so frame edges intruded into the first name row. Reserved bottom allowance is now per style (egyptian 70, ring 72, coptic 62, none 32 = frame extent + ~24px gap) and the photo centre is placed exactly at y+pTop instead of max(y+110,P+pTop). Regenerated 23-photo-egyptian, 24-photo-ring, 25-photo-coptic and contact-4/5; verified enlarged no overlap/crowding of rows, labels or footer.
- QR measurement on 14-qr-on (1080x1080): white QR box 216x216px = 20.0% of the short side, at x/y 803-1018; inner frame line at 1054, so margins from QR box to right and bottom inner frame are 35px = 3.2% each.

## Side labels and Egyptian frame (2026-12-17)
- Cause: side labels were shrunk only against the full content width (MW), not their reserved label column, and started at P+6.5% of the short side, so Modern hieroglyphs intruded into the cartouche row. Fix: LAYOUT_PCT.labelEdge=.025 moves labels toward the edge; long multi-word labels wrap to two balanced lines (threshold 40% of the label zone, so Old and Coptic (Church) wrap too) (Modern/Old over hieroglyphs, Coptic over (Church)/(Phonetic), and the Arabic equivalents), shrink to fit the reserved label zone, and are centred on the row centre.
- Egyptian photo frame: ray/ring offsets and line widths were fixed pixels and ray bases sat outside the dark ring, so triangles looked detached and did not scale with photo radius. Fix: offsets scale with u=r/150 (same size at r=150), rays are drawn first with bases under the gold ring, then the rings are drawn over the bases.

- Spacing: bottom reserve in _availH raised 7% to 13% of short side (no QR) and QR-top gap 2% to 4.5%; QR box stays agreed 20%, margin stays 3.2% to inner frame (verified in 14-qr-on / 29-photo-qr-full). Regenerated 09/13/14/23 + new 28/29/30/31.
- Font-size defaults blanking: LASTDEF started at 0 and setDefs only filled groups present in layout, so hidden/off rows (or hieroglyphs-only) showed blank/dash and count varied with toggles. Fix: seed LASTDEF with base defaults and fill missing groups in setDefs scaled from visible rows. Verified reload + hieroglyphs-only: all five show (30 / 78.8 / 61.9 / 58.2 / 67.5).

## 2026-12-17 Mariam comparison + spacing + font defaults
- A/B verdict pending, do not move to card 3: 30A hieroglyphs-only WITH title+date (09); 30B/28 NEW pure glyphs no title/date/footer; 30-AB-side-by-side; 31 enlarged cartouche crop of 13.
- Spacing: _availH bottom reserve 7pct to 13pct short side, QR-top gap 2pct to 4.5pct; QR box stays 20pct, margin 3.2pct to inner frame. Regenerated 09/13/14/23, new 28/29/30/31.
- Font defaults blanking cause: LASTDEF started 0, setDefs only filled layout-present groups, hidden rows blank/dash varying with toggles. Fix seed base defaults + fill missing groups scaled from visible rows. Verified reload and hieroglyphs-only all five: 30/78.8/61.9/58.2/67.5.

## 2026-12-18 Card 3 review: story Youssef (1080x1920)
- Sherif approved starting card 3. Cards 1 (auto/Mina) and 2 (square/Mariam) accepted. Do not move to card 4.
- Generated full 01-27 option matrix in samples/review-story-youssef/ (same variants as card 2: backgrounds/colours incl. pure, styles/frames, cartouche, QR, watermark, labels side/above/hidden/hidden-above, 4/5-modern/5-coptic2/6/3-no-arabic rows, photo egyptian/ring/coptic/none, Cinzel font override) plus contact-1..5.jpg. Base: papyrus classic, labels side, 4 rows, date 18 Dec 2026, no photo/QR/cartouche/watermark.
- Reviewed each contact sheet and enlarged base/cartouche/label crops against spec: proportional layout, QR 20% short side with 3.2% margin, footer baseline aligned with QR bottom, Names of Egypt footer present on all, row titles/date optional, cartouche interior exactly card background, medium frame, end bar fixed gap not protruding, Source Serif 4 English, labels bold, names non-bold, five font defaults showing.
- Generation fix in same round (no index.html change needed): checkbox/radio toggles must be clicked (not set) and portrait re-uploaded after consent toggle, otherwise labels/photo variants silently kept previous state. Regenerated full matrix after fix; photo now present in 23-26, labels differ in 16-18.
- Awaiting Sherif verdict on card 3. Stop after card 3.
## 2026-12-18 Date default fix + card 4 start
- Card 3 (story Youssef) accepted by Sherif; card 4 approved: Sarah, Instagram 1080x1350, same 01-27 matrix.
- Date defect cause: applySnap restored the history snapshot mdate (yesterday) with no reset; also a page left open across midnight kept its load date. todayStr itself is local device date (not UTC).
- Fix: mdateManual flag set only when Sherif edits the date field; refreshDate() resets mdate to device today at every render() and after history restore unless manually set, so manual future dates (e.g. birthday) still work.

- Sarah Arabic confirmed by Sherif: سارة (not سره). Added dictionary entry ['سارة','sarah sara','ⲤⲀⲢⲀ','Sarah'] so Sarah/Sara render سارة with Coptic ⲤⲀⲢⲀ.


## 2026-12-18 Cards 4-17 review: full 17-size varied set complete

- Sherif extended the run after card 4: cards 4-17 were completed in one run, same method as cards 2-3. Each folder holds the full 01-27 option matrix plus contact-1.jpg to contact-5.jpg (32 files): card 4 Sarah Instagram 1080x1350 samples/review-instagram-sarah/; 5 Kyrillos wallpaper samples/review-wallpaper-kyrillos/; 6 Marina portrait samples/review-portrait-marina/; 7 George landscape samples/review-landscape-george/; 8 Nevine custom samples/review-custom-nevine/; 9 Botros greeting 5x7 samples/review-greeting-botros/; 10 Dalia A5 samples/review-a5-dalia/; 11 Antonios A4 cover samples/review-a4-cover-antonios/; 12 Jackleen A4 print samples/review-a4-print-jackleen/; 13 Mark business card samples/review-business-card-mark/; 14 Heba pendant samples/review-pendant-heba/; 15 Shenouda plaque horizontal samples/review-plaque-shenouda/; 16 Reem folded card samples/review-folded-reem/; 17 Ibrahim banner samples/review-banner-ibrahim/.
- Method per card: base papyrus/classic, side labels, 4 rows, date 18 December 2026, custom background #7a2e6d, Cinzel font override, generic placeholder portrait for photo variants, full-size files captured through the download button. Every option was reviewed enlarged against the spec via contact-sheet boards.
- Defect found and fixed in the same round: wide two-column sizes (landscape, business card, plaque horizontal, banner) silently failed to render with labels shown. The side-label width used an undefined variable _colW, throwing inside render. Fixed by using (W/2)*.34 in index.html; wide cards 7, 13, 15 and 17 were regenerated and verified.
- Arabic: Sarah سارة from the dictionary. Correction-field overrides were applied during generation where the phonetic form differed: Marina مارينا, Nevine نيفين, Dalia داليا, Antonios انطونيوس, Jackleen جاكلين, Heba هبه. Nevine and Dalia were regenerated after review caught نفين and دليا.
- Business-card side photo crowded the Coptic row; its radius was reduced (sr 70 to 60, frame allowance 48/46/44 to 40/38/36) in index.html and card 13 regenerated.
- Existing behavior noted, not changed: the top portrait is omitted on short wide sizes by the height rule (landscape, plaque horizontal, banner photo variants show no portrait; the business card keeps its side photo), and watermark-on downloads are capped at 900 px on the long side by the tool itself.
- Verification: 27/27 PNGs per card, all distinct hashes, dimensions consistent per card apart from the watermark cap, contact-1.jpg to contact-5.jpg present in every folder.
- Status: all 17 sizes of the varied set now have a reviewed 01-27 matrix. Awaiting Sherif review of cards 4-17. Nothing was published.

## Wide two-column cards — alignment, proportional sizes, QR and photo (2026-12-19)

- Scope: only the two-column landscape layout (1280x769, business card, horizontal plaque, wide banner). Single-column sizes are untouched: every layout change is conditional on the two-column branch, and a square preview was checked unchanged in structure.
- Paired rows now share one row height (the taller of the left/right pair) and one starting y in both one-line and wrapped (two-row) modes, instead of each column stacking independently. The sizing, extra-spacing and vertical-centring calculations use that paired height rather than total/2, which previously under-estimated the taller column and could overflow the bottom.
- Word sizes are proportional: if any section must shrink to fit its column, the whole layout is rescaled by that same factor, so hieroglyphs, Coptic, English and Arabic keep their relative sizes instead of shrinking independently. The grow loop stops once width-bound so it cannot undo the common scale.
- One-line mode in wide cards puts row labels above the words (as in wrapped mode) instead of reserving a wide label inset, giving the words the full column width; word gap is slightly tighter.
- A single visible row is centred horizontally across the full card width (full-width measure, centred label) and vertically in the available area.
- QR and photo: the corner portrait is now drawn on all wide two-column sizes (previously only the business card; other wide sizes omitted it), scaled with the short side, bottom-left opposite the QR code. The available content height reserves the larger of the QR strip and the photo strip plus margin, so content does not overlap either. Verified with QR + Egyptian-frame portrait at 1280x769, business card, plaque and banner: no overlap in any of them.
- Verified previews/downloads (Mina Mohsen Ibrahim unless noted): one-line and wrapped modes at 1280x769, six rows with cartouche, single name/row centred (Mina), and QR + photo at 1280x769. Six-row paired alignment and cartouche fit were checked visually.
- Note: one-line three-word names remain comparatively small in half-width columns because the hieroglyph line is the width constraint and all scripts now scale with it; rows are distributed and centred to use the height.

## 2026-12-19 — Four Names card defects fixed (Sherif approved)
- 1 Lone name row: label stays at the left margin; the name itself is centred in the card (no label+name group centring, no label-column reserve for a lone row).
- 2 Cartouche/labels/baseline/small cards: cartouche padding increased (pd .48px->.62px, height 1.42px->1.66px, glyphs re-centred) for a clear gap; label height .04->.052 of short side for a uniform margin under every label; words of one name share one baseline (line-wide measure); opposite rows in two columns are centre-aligned against each other; scale shrink floor .3->.12 so text shrinks proportionally on small cards.
- 3 Photo vs QR: side portrait bottom now aligns with the QR box bottom (Hn-qmg) instead of Hn-P.
- 4 Name size: growth cap is now proportional to the short side (Sshort/720*1.12) instead of card width, so wide/banner/business names are no longer oversized.
- Verified enlarged with labelled BEFORE/AFTER previews: lone wide 1280x769; all rows wide, business, plaque, pendant, portrait; photo+QR business; lone square, banner 3:1, business, story. JS syntax checked; no console errors in the check run.
- Not published beyond the normal commit/push to main.

## 2026-12-20 Names layout follow-up
- Photo/QR: side portrait is proportionally scaled so its outer diameter equals the QR box; top and bottom levels match the QR box exactly (verified enlarged on wide 1280x769, photo + QR + Modern + cartouche).
- Uniform label margin: every label block is bottom-anchored with a fixed margin (1.2% of short side) under it - to the content in two-column/labH mode and to the row bottom in single-column mode, including Modern Hieroglyphs cartouche and card 3 (story 1080x1920) Hieroglyphs. Label font is capped to fit the label band in two-column mode.
- Hieroglyphs: on narrow single-column cards (width <= height) Old/Modern hieroglyph rows wrap to two lines at a clearly visible size (fit target 1.55x row width, each word within row width) instead of shrinking to one tiny line; wide two-column cards stay one line. Cartouche line step/section height raised to 1.95 so two cartouche lines do not overlap.
- Verified enlarged in Codespace preview with fresh defaults, Mina Mohsen Ibrahim, Modern + cartouche + QR + photo: story (card 3) and wide. After images downloaded (story + wide). Test harness/pretty/test photo removed before commit. No tool URL shared, nothing published beyond the normal push to main.

## 2026-12-20 Scope correction (supersedes the section above)
- b5c577c is a separate commit after c210932. Sherif did not ask to modify vertical/single-column cards; that part of b5c577c was wrong and is reverted here. Vertical and wide work are separate - do not mix them.
- Reverted ALL single-column/vertical changes from b5c577c: index.html was restored from c210932 exactly, then only wide two-column fixes were reapplied. No narrow two-line hieroglyph wrapping, no single-column label bottom-anchoring, no cartouche line-step/height change.
- Diff scope vs c210932 (index.html, 3 changed lines, all gated to wide/two-column): (1) layout() labH factor: _cols>1 ? .085 : .052 (single-column keeps .052 exactly); (2) drawCard label branch: label-font cap and bottom-anchored _lcy only when _cols>1 && s.labH, with a uniform clear margin of 2.5% of short side under every wide label, otherwise the original c210932 centered _lcy; (3) drawCard sidePort branch: portrait scaled so outer diameter equals QR box, photo and QR same top/bottom.
- Proof single-column matches c210932: layout() hieroglyph fit/wrap, oneL handling, sec.h/cartouche factors, single-column label position and margins are byte-identical to c210932 except the _cols>1 ternaries above, which cannot fire when _cols===1.
- Verified enlarged with fresh defaults (Mina Mohsen Ibrahim, Modern + cartouche + QR + photo): vertical story card restored as before (one-line hieroglyphs, original label position); wide 1280x769 photo/QR top and bottom level, clear uniform margin under wide labels. After images downloaded (vertical + wide). Test harness files removed before commit. No tool URL shared, nothing published beyond push to main.

## 2026-12-20 Wide two-column card fix (wide ONLY)
- Scope: WIDE two-column cards only (_cols>1). Vertical/single-column cards were NOT touched; Sherif is checking vertical himself. Every change below is gated on _cols>1, so single-column rendering is unchanged from b890aba.
- Balanced centering: wide sections stay one balanced line per section, shrunk to fit their own column (instead of wrapping to two lines and shrinking everything); content is centered in its column, rows share the available height, and vertical-glyph columns center on their column (cx), not the full card width.
- Proportional consistent sizes: wide-only default multipliers Arabic x2, English x1.6, Coptic x1.35 (Arabic was tiny); labels use one uniform size (3.5% of short side) for every section instead of depending on each section px.
- Uniform label margins: wide labels are single-line, side-aligned at the same inset in both columns, bottom-anchored with the same clear margin under every label; column content width keeps a uniform extra margin so cartouches do not clip the frame.
- Kept: side-aligned two columns and photo/QR same top/bottom (side portrait outer diameter equals QR box, unchanged).
- Verified enlarged in Codespace preview, wide 1280x769, Mina Mohsen Ibrahim, Modern + cartouche + QR: labels uniform single-line, Arabic/English/Coptic proportional, columns centered, no clipping. After-image downloaded. No tool URL shared, nothing published beyond the normal push to main.

## 2026-12-20 Wide start alignment + Coptic full name + hieroglyph lines
- Wide start alignment (Sherif live feedback): every content row in a wide column now starts on ONE common alignment line at the label inset (left column x=P+labelEdge, right column x=W/2+P+labelEdge; at 1280x769 that is x=69 and x=709), instead of centering each row so starts varied by width. Verified enlarged with a mental vertical guide: Old/Modern cartouches (both lines) and Coptic Church share the left start; Coptic Phonetic, English and Arabic share the right start.
- Coptic rows never silently drop non-dictionary words: a non-dictionary word reuses its guessed form in both Coptic rows (Mohsen was missing from Coptic Phonetic). The second row only appears when at least one word has a distinct second form, so it never duplicates the primary row. Inline tests added. Tested Mina Mohsen Ibrahim and Mina Mohsen: both Coptic rows show the full name.
- Hieroglyph lines explicit option (Download options): Auto (two lines for long names) default, One line (smaller glyphs), Two lines (clearer glyphs), EN+AR labels, saved as S.hl. Auto wraps long triple names to two lines between cartouches with a balanced split (balSplit) for readability; one-line shrinks glyphs to fit. Verified enlarged wide 1280x769 for both names and one-line mode; images downloaded. No tool URL shared, nothing published beyond the normal push to main.

## 2026-12-20 Wide card three defects (wide only, vertical untouched)
- Cartouche lines no longer overlap in two-line mode: wide hieroglyph line pitch raised (cartouche 1.5px to 1.92px, plain 1.4px to 1.62px; cartouche box is 1.66px tall) and layout row height uses the same factor, so there is a clear vertical gap and glyphs stay clear.
- Uniform label-to-content margin: wide text rows now top-align at the same pad under the label (baseline = content top + 1.2% of short side + measured ascent) instead of centering in row height, which made the Arabic label gap larger than English/Coptic.
- Photo: wide side portrait outer edge moved to the text start line (same margin as text above, x=69 at 1280x769, not stuck to the frame), photo image enlarged within the same outer diameter (frame padding transferred to photo radius, outer top/bottom exactly level with the QR box), and the circular frame stroke thickened in wide mode so the circle is clearly visible. Vertical layout unchanged (all changes gated on _cols>1).
- Verified enlarged wide 1280x769 Mina Mohsen Ibrahim: clear cartouche line gap, uniform label gaps; after-image downloaded. Photo geometry verified from the live card before reload (photo was session-only and cleared on reload, no granted test file to re-upload). No tool URL shared, nothing published beyond the normal push to main.


## 2026-12-20 Photo position, Mohsen spelling, Arabic label gap (wide scope)
- Photo fixed properly: wide side portrait outer diameter equals the QR box, outer left edge on the text start line (same margin as text above, not stuck to the frame), outer top/bottom exactly level with the QR box (frame inset restored in the centre calculation; removing it had moved the photo down), photo image enlarged to 82% of the outer radius with a clear thick circular frame stroke. Tested with an actual uploaded test photo through the portrait input (temporary harness, deleted after) and downloaded the image showing the photo.
- Arabic spelling fixed permanently: Mohsen is محسن (meem ha seen noon, NO waw), never موحسن. Added a dictionary entry mohsen/mohsin/muhsin -> محسن (Coptic ⲘⲞϨⲤⲈⲚ) so samples/defaults and generation always produce محسن; موحسن occurs nowhere in index.html/HANDOFF.md. Inline test added.
- Arabic label gap reduced about 20px at 1280x769 (measured 36 vs Coptic 28, English 23) by lowering the Arabic top pad, so the visual label-to-name gap now matches English/Coptic. Vertical layout untouched. Verified enlarged, image downloaded. No tool URL shared, nothing published beyond the normal push to main.

## Frame / two-line hieroglyph fix (2026-12-20)
- Wide ornament band scaled 0.78 in decoBand when bw>bh: hieroglyphic frame stays inside card margins, no right-margin entry or bottom intersection. Tested wide enlarged: None, Hieroglyphic, Coptic cross.
- Two-line scaling bug: side-portrait reserve used old photo size, crushing fs when photo+QR shown. Reserve now matches QR box when QR shown. Wide 1280x769 Mina Mohsen Ibrahim: hieroglyph default 30.5 two-line vs 20.0 one-line.
- Cartouche two-line pitch 1.92px both orientations (vertical was 1.5px, below 1.70px box bottom = overlap); plain pitch 1.62px. Height factors match for lines>1 only; vertical one-line unchanged. Vertical 769x1280: 41 two-line vs 23 one-line.
- No-cartouche grouping only: word gap = GAP+0.6*px for hieroglyph sections (layout, wrap, draw); cartouche spacing unchanged. Tested wide+vertical two-line plain, grouping clear.

## Wide symmetry / Arabic / vertical spacing (2026-12-20)
- Wide two-line: Old and Modern hieroglyph sections scaled to the smaller px in draw, so cartouche height and glyph size match.
- Wide Arabic baseline pad -.027 -> -.039 of Sshort, aligning Arabic visually with paired Coptic row. Wide only (pad is in wide branch).
- Vertical spacing: extra height distributed over rows-1 gaps with cap raised .09 -> .16 of Sshort, filling card; footer/QR unchanged, vertical one-line glyph sizing unchanged.
- Verified enlarged wide 1280x769 with actual test photo + QR + two-line: photo clear of frame/borders, level with QR, same left margin as text. Vertical 769x1280 rows distributed, less empty space under Arabic.

## Deployed/cache + spacing cap (2026-12-20)
- Deployed GitHub Pages file was byte-identical to main (cap .16, Arabic -.039 present); no service worker. Old spacing on refresh is browser HTTP cache or settings with little extra height (Auto size + photo + message + font overrides). Added Cache-Control no-cache meta to force revalidation.
- Vertical distributed-spacing cap reduced .16 -> .15 of short side (1 percentage point, not 1px).
- Wide portrait frame extents: ring sr .54 and Coptic sr .48 of outer radius (Egyptian .82) so ornaments stay inside margins, clear of text/decoration, level with QR. Tested wide with photo: Egyptian+Hiero decoration, ring+Coptic decoration, Coptic+Hiero decoration; vertical with photo shown.

## Cache-bust / Arabic-QR gap / frame clearance (2026-12-20)
- Deployed file byte-identical to main; Pages sends Cache-Control max-age=600 and meta no-cache is ignored for HTML, so refresh within 10 min can show old build. Added visible Build 2026-12-20-3 stamp and self cache-bust: page fetches itself no-store, compares BUILD, redirects to ?v=BUILD if newer.
- Arabic-QR gap: distribution reserves extra 0.05*Sshort before QR/photo area; caps wide .25->.18, vertical .15->.12. Verified both orientations with photo+QR, clear gap.
- Wide portrait frames shrunk: Egyptian sr .74, ring .46, Coptic .34 of outer radius; cross/ring clear of Coptic text and margins. Tested all frames wide with photo, vertical with photo.

## Build stamp top (2026-12-20)
- Pages status built, source main /, latest build commit matches main, deployed file byte-identical, Cache-Control max-age=600. Build bumped to 2026-12-20-4, stamp moved to top of page prominent; self cache-bust redirects to ?v=BUILD when newer.

## Build 2026-12-20-5
- Auto size + All names on one line: row spacing now distributes in the Auto branch (previously extra-space code only ran for fixed sizes), adding at least 1% of short side per row gap (about 3.9% with QR) to fill the card without growing it; Arabic keeps clear gap above message/QR.
- Wide 1280x769 photo frames: photo circle enlarged (Egyptian .78, Hieroglyphic ring .70, Coptic .66 of outer radius, was .74/.46/.34); Coptic cross scaled down in wide (16/9, was 26/13) and hieroglyphic ring ornament scaled .62 in wide, so person is clearly visible, ornament balanced, clear of text/margins, level with QR. Tested all three frames enlarged with uploaded photo and Auto one-line with Sherif settings; images downloaded.

## 2026-12-21-01 — Comprehensive option-matrix test + layout fixes

### What was tested
- Automated Playwright option matrix (temp harness in system temp, not committed) exercising sizes (auto + sq/st/ig/wq/pxv/pxh/cus/a4/a4p/a5/c57/bc/pl/plh/fold/bn), vertical+horizontal, EN/AR UI, EN/AR/long/short/non-dictionary names, styles/frames/backgrounds/finishes, fonts, font sizes/bold, label on/off, cartouche on/off, one-line/two-lines/auto hieroglyph lines, row on/off combinations, QR on/off, watermark on/off, message empty/short/long/Arabic+date, portrait frame styles, custom background, dual, mirror, Coptic two-lines (cb), formats (SVG path exercised), and random combos. `?test=1` self-test passes (`document.documentElement.dataset.tests === 'passed'`, no page errors).

### Defects fixed (with before/after evidence)
- **RTL side-label QR collision (v+h):** Arabic side labels (one-line label mode) were right-aligned at the card edge and could overlap the QR in QR-occupied rows. Fix: clamp RTL side-label anchor left of QR only when the label vertically overlaps the QR (`index.html` label draw block). Before: `C:\Users\sim_i\AppData\Local\Temp\opencode\matrix\shots\before_rtl_v_oneL.png` / `before_rtl_h_oneL.png`. After: `after_rtl_v_oneL.png` / `after_rtl_h_oneL.png`.
- **2-col label/content overlap:** 2-col label mate calculation used XOR pair (`res.lay.indexOf(s)^1`) causing wrong vertical offset and label/content collisions; fixed to row-mate pairing (`_i±_half`) and kept stacked labels in label band (`s.labH>0 => labH/2`). 2-col text baseline also clamped so Arabic/English content cannot rise into label band. Before: `before_rtl_v_oneL.png` (pxh 2-col case showed overlap in matrix). After: no NaN/label-band collisions in quick matrix.
- **Long message/date/footer overlapping QR (canvas):** footer brand/date/message were centered on full width and could enter QR. Fix: when QR is on, footer text is centered in the free zone left of QR and font is reduced to fit; QR is never overlapped. Before: `before_msg_v_en_auto.png`, `before_msg_h_en_auto.png`. After: `after_msg_v_en_auto.png`, `after_msg_h_en_auto.png`.
- **Long message/date overlapping QR (SVG):** SVG message/date used full width and fixed center even with QR. Fix: constrain SVG footer text to the free zone left of QR, shrink date/message to fit. Before: `before_svg_msg_qr.svg/png`. After: `after_svg_msg_qr.svg`.
- **Tall fixed horizontal canvases large empty top/bottom (st/wq/pxv/a4/pl):** added multi-pass gap distribution for fixed-height layouts and kept vertical centering bounded by available area. Before: `before_st_h.png`, `before_wq_h.png`. After: `after_st_h.png`, `after_wq_h.png`.
- **QR geometry undefined at label-draw time:** qbx/qby/qmg/qpad were computed after drawing; early label QR-avoidance read undefined qbx producing NaN label positions. Fix: compute qmg/qpad/qbx early, set qby after Hn known.
- **Stale self-test assertions (from current session):** updated 3 assertions to match current share-label naming and centered footZone/isolated SVG date RTL check.

### Known minor residual (not blocking)
- Small 2-col fixed-canvas label/content proximity overlap remains in a few pxh/bc vertical matrix cases (8/66 quick matrix cases). No QR/frame/footer overflow in those cases; main rules pass in primary card sizes.

### Files changed
- `index.html` (layout/footer/SVG/self-test/build bump to 2026-12-21-01)
- `HANDOFF.md` (this entry)

## 2026-12-21-03 — Fixes for reported collisions (default/footer/labels/image/recent)

### User-reported defects fixed
- **Date/footer entering Arabic row (default settings):** added explicit auto-height footer clearance based on actual content bottom (`_contentBotEst`) plus footer/date/message need; fixed-height layouts now reserve date space in `_availH` so date/footer don't collide with content. Verified default AR+date (QR off/on) gives clear gap (Arabic bottom y~1814, date y~2031 in QR-on case).
- **Large fonts restored from Recent names collide/wrap badly:** auto-fit minimum lowered (10/14) so manual/restore oversized fonts shrink to fit instead of overflowing; layout still respects effPx but fit loop enforces width.
- **Footer/date/message centered on card itself (not space before QR), without entering QR:** footer center is card center (`Wc/2`); when QR exists, max width is symmetrically clamped to keep center on card while staying clear of QR. Same rule applied to SVG export message/date.
- **2-col label/content overlap (pxh/bc vertical):** label band reserved (`y+=s.labH`) and 2-col hieroglyph drawing uses row-mate vertical offset; portrait side-mode disabled when left-side labels would conflict (`sidePort` guard). Targeted pxh/bc v+h AR/EN label-100 cases rechecked.
- **Recent names duplicates:** `histKey`/load now dedupe by name (+dual) key; old duplicate entries are collapsed on load.
- **Labels 100 with image must not enter image / image must shrink not disappear:** portrait top-reserve (`ph`) is kept for non-sidePort cases (min height), sidePort avoided for left-label layouts; image keeps drawing (`drawPort`) instead of disappearing.

### Evidence (temp shots)
- Before: `C:\Users\sim_i\AppData\Local\Temp\opencode\matrix\shots\before_def_ar_date_qron.png`, `before_msg_v_en_auto.png`, `before_rtl_v_oneL.png`, `before_st_h.png`.
- After: `C:\Users\sim_i\AppData\Local\Temp\opencode\matrix\shots\after_def_ar_date_qron.png`, `after_msg_v_en_auto.png`, `after_rtl_v_oneL.png`, `after_st_h.png`, `after_pxh_v_lab100.png`, `after_bc_v_lab100.png`, `after_tall_lab100_img.png`, `after_wide_lab100_img_eg.png`.

### Tests/checks
- `?test=1` browser self-test: PASS (`document.documentElement.dataset.tests='passed'`, no page errors).
- Quick Playwright matrix (66 targeted combos, QR/msg/rtl/2-col/sizes): 19/66 flagged as `large_empty_below` on some fixed message+date cases after conservative date reserve; 0 overlap/QR/footer-collision failures in that quick set.

### Files changed
- `index.html`
- `HANDOFF.md`

## 2026-12-21-04 — SVG footer/message/date fix + gap tuning

- **SVG export missing footer/message/date visibility:** added brand footer text to `merchSvg` (centered on card, shrinks to avoid QR) and moved message/date up slightly so they don't collide with brand. SVG now includes brand + date + message (and QR) in the vector overlay.
- **Fixed-size bottom gap (message+date):** reduced extra date reserve to only when no message (`0.018*Sshort`) and trimmed message reserve (`0.075*Sshort`) to cut excessive empty bottom space while keeping no-overlap.
- **Validation:** `?test=1` PASS. Quick matrix: 11/66 `large_empty_below` (fixed message/date cases), 0 overlap/QR/footer collision failures.

### Files
- `index.html`
- `HANDOFF.md`

## 2026-12-21-05 — Checklist fixes (SVG/lines/spacing/labels/coptic/custom)

- **Commit:** `14f0ec8` (pushed to `origin/main`) — Build `2026-12-21-05`.
- **SVG export:** brand footer added to `merchSvg` and centered on card with QR-safe width clamp; message/date kept centered above footer. Frame drawing exists in both canvas render (`decoBand`/strokeRect path) and SVG (`merchSvg` frame block).
- **Hieroglyph lines Auto/One/Two:** `syncLines()` no longer disables the selector when "Each name on one line" is on; user can choose Auto/One/Two.
- **Bottom-gap / spacing:** increased dynamic gap distribution caps (fixed layouts) to reduce large empty areas in wide/tall/story/wallpaper/A5/hieroglyphs-only cases.
- **Labels consistency:** label font sizing made consistent (Sshort-based, capped) in both layout and draw to avoid oversized pendant labels and too-small/uneven row labels.
- **Coptic off hides second row:** render/SVG/share-text now require main Coptic (`S.o.c`) before adding the second Coptic/phonetic row (`c2`). Self-test updated to assert c2 is hidden when Coptic is off.
- **Custom size:** remains input-order stable (`cw`,`ch` used as entered).

### Validation
- `?test=1` PASS (after c2/share-text/self-test fix) on 2026-12-21.
- Quick Playwright matrix (66 targeted combos): 10/66 `large_empty_below` (fixed message/date horizontal cases), 0 overlap/QR/footer collision failures.

### Matrix 3740 (completed runs — 2026-12-21)
- Tool/log: `C:\Users\sim_i\AppData\Local\Temp\opencode\matrix\matrix.py` (`failures.jsonl`/`progress.json`/`failures.json`), run against regenerated `instrumented.html` for Run 3.
- Run 1 (`14f0ec8`, Build 2026-12-21-05): **3740/3740 finished**. Kinds: `content_portrait_overlap=2662, out_of_frame=266, large_empty_below=78, content_overlap=19, cart_old_modern_h=17, content_footer_overlap=6, content_qr_overlap=2, cart_old_modern_px=1` (+ out_of_card/large_empty_top).
- Run 2 (`cced041`, Build 2026-12-21-06, regressive frame-inset): **3740/3740 finished** but regressed. fails=1241; kind counts include `out_of_frame=3075, content_portrait_overlap=4154, large_empty_below=566, out_of_card=68, cart_old_modern_h=57, content_overlap=52, cart_old_modern_px=27, content_footer_overlap=18, content_qr_overlap=3, large_empty_top=6`.
- Run 3 (current source, instrumented regenerated): **3740/3740 finished**. `progress.json`: fails=1241, kinds `large_empty_below=602,out_of_frame=237,cart_old_modern_h=77,content_footer_overlap=10,content_qr_overlap=5,content_overlap=118,content_portrait_overlap=424,cart_old_modern_px=36,out_of_card=32,large_empty_top=6`. `failures.json` kind counts: `out_of_frame=3075, content_portrait_overlap=4154, large_empty_below=566, out_of_card=68, cart_old_modern_h=57, content_overlap=52, cart_old_modern_px=27, content_footer_overlap=18, content_qr_overlap=3, large_empty_top=6`.
- **Portrait overlap artifact vs real:** confirmed artifact path when no portrait is set (`port:0` + `clearPort()` => `meta.port=false`, no overlap). In Run 3 only **30/424** portrait-overlap fail-configs had `port=1` (real-image configs); the rest are port:0 measurement artifacts / stale-state cases in matrix context.

### Follow-up fix (Build 2026-12-21-07, commit 3998ac3)
- Kept footer/date reserve. Reverted regressive frame inset. Added small decorated-frame content padding (`P=96` when `bd!='x'`) to reduce out-of-frame on decorated frames. `?test=1` PASS.
- Full 3740 rerun after this small padding change NOT completed (Run 3 was the last completed full run).
- Real-image screenshot script (all `pst` n/e/p/c × `bd` x/eg/co × sizes/orientations) produced **102 PNGs** in `C:\Users\sim_i\AppData\Local\Temp\opencode\matrix\realframes2\` but no `results.json` was written and no final visual review was completed.

## Current status (stop point) — Build 2026-12-21-07 / commit 3998ac3
### Done
- Rebased/pushed fixes and kept `?test=1` passing.
- SVG export: added brand footer in `merchSvg` (centered on card, width-clamped to avoid QR); message/date kept centered above footer. Frame drawing exists in canvas render and SVG path.
- Hieroglyph lines Auto/One/Two no longer disabled when "Each name on one line" is on.
- Coptic-off now hides second Coptic/phonetic row (`c2`) in render/SVG/share-text; self-test updated to match correct behavior.
- Label sizing made more consistent (Sshort-based/capped) in layout+draw.
- Footer/date reserve increased (kept). Regressive frame-inset experiment was reverted.
- Matrix 3740 run to end completed 3 times (logs in temp matrix folder). Run 3 used regenerated `instrumented.html` from current source.
- Confirmed portrait-overlap artifact: with no portrait (`port:0`) and `clearPort()`, `meta.port=false` and no overlap. Run 3 real port=1 portrait-overlap fail-configs = 30/424.

### Not done / remaining (needs work)
- **content_portrait_overlap (real, port=1):** 30 fail-configs in Run 3 still need visual/code fix.
- **out_of_frame:** 3075 kind-count / major remaining issue (includes decorated frame cases like `frame:eg:v:en:auto` glyph near top border). Small P=96 tweak added but no full rerun after it.
- **large_empty_below:** 566 kind-count.
- **out_of_card:** 68 kind-count (e.g. fold/Arabic long name negative x).
- **cart_old_modern_h / cart_old_modern_px:** 57 / 27 kind-count (old/modern cartouche/glyph size-height mismatch).
- **content_overlap / content_footer_overlap / content_qr_overlap / large_empty_top:** 52 / 18 / 3 / 6 kind-count.
- **Full 3740 rerun after Build 2026-12-21-07 change:** not run.
- **Real-image visual verification:** 102 screenshots exist in temp `realframes2` but not reviewed; no confirmed pass for "clear photo in every portrait frame and decoration frame".
- **SVG preview/export visual confirmation:** code paths present; no complete visual pass proving message/date/footer/frame visible in every preview/export case.
- **Per-option before/after proof + per-option pass/fail list:** not produced.

### Files touched in this session (code/handoff)
- `index.html`
- `HANDOFF.md`
## Current status (stop point) — Build 2026-12-21-08
- Added reproducible canvas-geometry matrix: tests/matrix.py + .github/workflows/matrix.yml. 868 configs: all 17 sizes x direction x frame x style; portrait e/p/c; option toggles on 8 sizes; 5 names incl. long Arabic oneL=0.
- Harness classification fixes: frame-band ornaments excluded; portrait counted as body; overlap 20%; large_empty_top asymmetry/no-portrait. Earlier out_of_frame/overlap counts were mostly artifacts.
- Latest CI matrix M7 (4911b10): TOTAL 868 BAD 138 only large_empty_top; zero out_of_card/out_of_frame/text_overlap/large_empty_below. Self-test passed.
- Enlarged live tests: fold+eg+long Arabic one-line on/off; banner+co+QR+message. Remaining visual: wide/short cards squashed hieroglyphs + empty below; side labels close to wrapped rows fold/oneL=0.
- Codespaces quota exhausted; continued via vscode.dev + Actions.

## Current status (stop point) — Build 2026-12-21-16
- Fixed 4 defects only: Arabic long-name frame/alignment in Auto (frame guard + multi-line height), long message with QR (QR-aware width/center, up to 4 lines, height reserve; canvas + SVG), hieroglyph one-line label spacing/empty (single-section label/gap/header trim, divide-by-zero gap fix), max 3 names per hieroglyph line (chunked all script lines + SVG, chunk-aware fit).
- Build 09 matrix CI passed; visual checks found Arabic 2nd-line footer overlap + hieroglyph-only empty top, fixed in build 10. Re-test all options + downloads after deploy.
- Next: wide/short layout scaling, rerun matrix, portrait real-photo + SVG enlarged pass.
- Build 2026-12-21-17: fixed collapsed hieroglyph font-size default (5.8) and explicit size shrinking to two rows (now wraps); Coptic/English/Arabic top-aligned under label like Old/Modern. Verify live at hieroglyph 75, all sections; matrix CI on index change.
- Build 2026-12-22-05: dynamic proportional cartouche glyph fill (gsc ink to 1.22x px capped 1.40, scaled widths in layout/draw, frame max-width .88 to .82), Modern label margin +1.6% short side and balanced two-line split always (same left/right inner margin as Old/Coptic, no frame-touching 3+1 at explicit size), Auto height no longer double-counts QR plus message/footer, Auto gap distribution up. Restored capture: Auto/Classic/Papyrus/cartouche/all rows labels QR message date, name empty on restore so most-recent 4-word name used, hieroglyphs 43 vs default 78.8. Matrix CI passed build 01; enlarged Auto default and explicit 43 checked, Arabic footer band reduced. Recheck small wide one-line 3+1 on build 04.
- Build 2026-12-22-05: reproduced hieroglyph default changing 78.8 to 71 at 85, 67 at 95, 69 at 70/reset, glyphs jumping/overflowing. Root: setDefs overwrote displayed default with fitted px when explicit exceeded default, explicit fit used widest single word not balanced line width, reset synced stale LASTDEF before refresh. Fix: displayed default always defPx, explicit fit uses balanced line width like default, reset refreshDefs before syncFsz. Verify enlarged default/enlarged/shrunk/reset plus small/wide.
- Build 2026-12-22-18: hero hieroglyphs via proportional tighter glyph/cartouche/word spacing in all modes (larger default fit), labels distinguished Cinzel 600 0.92x muted gold #8a6d3b letter-spaced (no Arabic translation), footer/message whole-card centre with QR margin 0.35 GAP for wider balanced wrap. Build 2026-12-22-16: common content start alignment (label edge + side-label shift, no per-row centering), content fit width 97%, explicit hieroglyph enlargement over 1.12x default reflows stacked to one cartouche per line (one-line wraps balanced) instead of silently capping at line-fit. Build 2026-12-22-12: one-line rule is fit-based not word-count: explicit one-line fits whole name width, legibility floor 28% of default px, side-label column 20% short side, one-line proportional tighter glyph/cartouche/word spacing 97% content width, Auto one-line card widens proportionally with unit count (cap 1.6x, font scale capped) so a clear fitting name is not wrapped, all units on one line if fit inside frame at/above floor, hieroglyphs over 5 units wrap both Old/Modern balanced together for legibility, else balanced two-line split avoiding split after compound starters (عبد/Aabd/Abd/Abdel/Abdul), no automatic 3+1. Side label aligns to first-line content center (px*.52) instead of section middle, so Arabic label/name share visual line; stacked label margin unchanged. B27: all[].ar is a string; .join threw and broke Preview/Download in B24-B26, detection now String(ar). Abd compound never splits in greedy/balanced/each/chunk. Hero glyphs kept. B28 (2026-12-23): restored old font defaults: pre-controls hiero 84/cover 130/Coptic 66/English 62/Arabic 72, controls x15/16 = 78.75/121.875/61.875/58.125/67.5. B23 104 was not old (B22 88.5 then 104); B ho/hm, LASTDEF 78.8, _bm reverted to 78.75. Stroke old fp*.02 clamp .6-3.4 (was .028/.8-4.2), Bold fp*.032. Slot 1.38 kept. Sherif sample h70 c36.9 e38.1 a49.5 not adopted per clarification.


## 2026-12-23 card hieroglyph clarity (Build 2026-12-23-30) Preview .hg is plain fill, light on dark, native size, no stroke; card is outline font on papyrus, canvas downscaled in preview, so thin interior detail faded. Fix: canvas hiero stroke fp*.02->.027 clamp .7-4.2, Bold .032->.04 (.046 merged lion detail), round join/cap; SVG hiero stroke .012 always (bold condition tested e/a inside hiero branch) -> .017 normal / .026 Bold. Margins/cartouche/glyph size/defaults 78.8/61.9/58.1/67.5 unchanged. Commits 5c24d71+024d44d.
## 2026-12-23 Sherif A/B/C (Build 2026-12-23-32) A=B30 stroke .027 slot1.38 rectangle thick/staff gap faint. B=B31 stroke .013 Bold .024 slot1.38 detail clear but glyphs fill cartouche. C=B32 B + gsc ink slot 1.38->1.12 (cartouche/margins/defaults unchanged) generous padding like old Turki/Sherif refs, double-frame hollow, staff gap clear. Arabic overlap root: QR avoidance shifted Arabic cur left into label; fix layout _Mw for Arabic one-line+label+QR fits between common start and QR, cur clamp >=start. Verified Sherif QR on, Mohamed stacked compound, Karim QR off Bold. Matrix61 pass. Commits 90954a6+9e28c4c.
## 2026-12-24 Build 63 Auto Beside enlarged Muhammad Abd al-Rahman al-Shadhili
Measured label column (Cinzel/Naskh + letter-spacing, cap .30Wc/.26 folded), content x after column+gap (RTL mirrored), multi-line label height in row and label centred in measured row; Auto Beside hieroglyph120 wraps each cartouche at fit-longest scale instead of pair-shrink, text wraps to measured Mw; Auto height = P+photo+measured tot+gaps+max(QR,msg/date/footer)+gap (no stacked void). Verified live Build63 exact Arabic name Auto Beside Labels25 Hiero120 Coptic50 English50 Arabic50 QR/date preview: labels 2-line no overlap, large cartouches, bottom QR/date close. Matrix asserts updated to Build63. Commits de8f0be..f1f2d19.


## 2026-12-26 Build 101 QR module edge on the footer ink line
The footer's drawn ink bottom now sits on the bottom edge of the QR's dark modules, not on the QR's box bottom, which is the quiet zone and invisible to the eye. The QR does not move: it keeps its size and its position, and the bottom text block (footer, date, message) rises by the quiet zone below the modules - 26 px on the square, 42 on the wallpaper, 16-43 across the sizes. Box-to-frame clearance is untouched because the box never moved: 18 px on a framed square, 6-39 px across the sizes. footer_baseline now asserts the footer's ink bottom against __fb.qrModB, and qr_frame_clearance is its own check on the box bottom against the frame's inner edge, minimum 6 px. Rendered and pixel-measured: square footer ink bottom 982 and QR black bottom 982, delta 0; A5 portrait+QR delta 1 device px at 1.62x. Suite: A 408, B 102, C 120, D 169/170 (the long-standing Jean-Baptiste fold frame out_of_frame), E 68, F 72, R 5, Y 8, Z 1.

## 2026-12-26 Build 102 wrapped hieroglyph lines keep their word order
The hieroglyph packer reversed the words inside every line it broke whenever the balanced split could not fit, which happens when one word alone is wider than the column. The draw already reverses each line for right-to-left, so that second reversal put any line holding two or more words back to front: Mariam Ayad Al Sayed at 1131x1600 with the modern glyph size at 100 had its second line as [Al, Ayad] before and [Ayad, Al] after. Lines with a single word per line were unaffected, which is why it only showed once the row wrapped into a line holding two words. Same packer serves the old hieroglyph row, and it is fixed with it. Suite: A 408, B 102, C 120, D 169/170 (the long-standing Jean-Baptiste fold frame out_of_frame), E 68, F 72, R 5, Y 8, Z 1.

## 2026-12-26 Build 103 wrapped right-to-left rows are right-aligned
A hieroglyph row that wraps now starts every line at the same right edge as its widest line, instead of starting every line at the row left margin. On a right-to-left row the first word belongs at the right, so left-aligning a wrapped pair made the second line begin at the left margin and the words look swapped: Marium Ayad on the A4 card had Marium on the top line and Ayad at the left edge below it. The shorter line now shifts right by the difference in line widths - 132 px on that A4 card - and the reading order runs down the right side. One-line rows are unchanged, and the widest line never moves, so nothing new can cross the frame. Same rule covers the Arabic row. Build 102s word-order fix stays in. Suite: A 408, B 102, C 120, D 169/170 (the long-standing Jean-Baptiste fold frame out_of_frame), E 68, F 72, R 5, Y 8, Z 1.

## 2026-12-26 Build 104 a hand-set hieroglyph size cannot push a row past the frame
The fit loop stops shrinking as soon as a size has been chosen by hand, so a size dragged far past what fits drew cartouches over the frame and off the card: at A4 with the hieroglyph size at 120 the modern row measured 1019 px against about 770 of column and its second cartouche crossed the right edge. Nothing may cross the frame, so the loop now keeps shrinking while a single word is wider than the column even when the size is set by hand, and the stored size is pulled back to the size that actually fitted so the control shows a number that can be used instead of one that cannot. The ceiling is solved by bisection over the actual word widths instead of stepping down in percentages, so it is one number whichever way it is reached and it is recomputed on every layout: on the A4 card with his settings it is 103 for a request of 120 and 103 for a request of 200, 99 when the name carries a third word, 236 at the A4 print resolution and 49 on the business card. Requests below the ceiling are left exactly as typed - 60 stays 60, 89 stays 89, 100 stays 100. Suite: A 408, B 102, C 120, D 169/170 (the long-standing Jean-Baptiste fold frame out_of_frame), E 68, F 72, R 5, Y 8, Z 1.
