# Faults in the live data met in this audit

Nothing here has been changed.

| Where | Fault |
|---|---|
| Juv. 3/4 | Our Greek opens chapter 4 at 469a27 (κατὰ δὲ τὸν λόγον). Ross's chapter 4 opens with the English of 469a23-26 (κατὰ μὲν οὖν τὰ φαινόμενα, "Thus if, on the one hand, we look to the observed facts"). So the English of 469a25 stands in his chapter 4, and live 469a27 stands on the words of 469a23. |
| PA 652a35 | The Greek line is in II.7; the live number stands in II.6. |
| PA 678a20 | The Greek line numbers go from 19 to 21 at 678a. The live number 20 has no Greek line of its own. It is left out of the proposed file. |
| Sens. 1/2, PA II.5/6, III.2/3, III.4/5, III.9/10, III.10/11 | The same: our Greek and the English divide the chapters a sentence or more apart (437a18-19, 651b17-19, 664a12, 667b10-12, 672b8-9, 673a32-b3), so the number at the chapter head, or near it, stands on another line's English. |
| PA 674b20 | Ogle's text has "completely-for": a hyphen where a dash belongs, so the two words count as one. |
| 456b1, 686b1 | Column starts with no number in the live file and no entry in the anchors. |
| 442b30, 447a30, 447b30, 452a30, 452b30, 668b35 | Greek lines with no number in the live file. |
| IA 704b | Our Greek for 704b begins at line 4. 704b4 is treated as the column's first line. |

**PA III.10/11 and 673b1.** The first three lines of column 673b stand in Ogle's chapter 10 ("it is of this, solidified and coagulated", word 945 on), in the chapter before the one where the Greek opens
the column. The build on claude/ross-moved-lines (9b842564) can now reach them, so 673b1 stands on its own words. It needs two things besides the number: the move in `moved-lines.json` (673b1-3 are
printed at the end of 673a), for the manifest's `moved_lines`; and the entry 673b4 in the proposed file, `cut: true` and `number: false`, which opens 673b at "The viscera are enclosed each in a
membrane." and prints no number. An older build stops on this file. Moving "The purposes, then, for which the viscera severally exist … differ from other parts." to the head of chapter 11 would mend
the break itself and make both unnecessary.
