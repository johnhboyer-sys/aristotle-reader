# What the handbooks say, and what it means for the word card

Read on 30 December 2026. Apple's pages came from the data files behind developer.apple.com, Google's through a browser. Both
answered in full.

| Point | Apple | Google (Material 3) | For the card |
|---|---|---|---|
| Kind of thing | A sheet can be nonmodal on iPhone: the page behind stays in use ([sheets](https://developer.apple.com/design/human-interface-guidelines/sheets)) | A standard bottom sheet "co-exist[s]" with the page; no dimming ([bottom sheets](https://m3.material.io/components/bottom-sheets/guidelines)) | Nonmodal, no dimming. The text stays readable and tappable |
| Height | Rests at set heights ("detents"), custom ones allowed; medium is about half. More on expanding | Size is "determined by the space those elements occupy". A modal sheet starts at 50% at most | As tall as what it holds, 45% at most; 75% when opened up |
| Handle | Include a grabber on a resizable sheet; a tap on it cycles the heights | The same; it needs a button's role, and the top 48dp takes the drag ([accessibility](https://m3.material.io/components/bottom-sheets/accessibility)) | A handle that drags and can be pressed |
| Closing | "Support swiping to dismiss" | Swipe down, or a close button | Swipe, tap on the text, ×, Escape |
| Drags | Offer a button for every gesture; targets 44pt ([accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)) | "Single-pointer alternative for any action that can be completed by dragging"; 48dp ([structure](https://m3.material.io/foundations/designing/structure)) | Every drag has a button. 44px (today 40) |
| Card beside the word | "Avoid displaying popovers in compact views"; must not cover what opened it ([popovers](https://developer.apple.com/design/human-interface-guidelines/popovers)) | Rich tooltips are "best used for longer text like definitions"; two buttons at most ([tooltips](https://m3.material.io/components/tooltips/guidelines)) | **They disagree.** Apple followed for the recommendation: beside two narrow columns it covers the lines being read. Built as the second design so John can judge |
| Another word | Let one tap close one popover and open the next | A new tooltip closes the old | The card changes what it holds, in place |
| Movement | "Generally avoid adding motion to UI interactions that occur frequently"; brief; optional ([motion](https://developer.apple.com/design/human-interface-guidelines/motion)) | 50-200ms for small things, 250-400ms for larger ([durations](https://m3.material.io/styles/motion/easing-and-duration/tokens-specs)) | 160ms over 14px on opening, 180ms on a change of height; none under reduced motion |
| Text size | Allow 200% | - | To test when built |
| Wide screens | A panel can show the details of the selected item and follow the selection ([panels](https://developer.apple.com/design/human-interface-guidelines/panels)) | Side sheet from expanded widths; the body makes room for it ([side sheets](https://m3.material.io/components/side-sheets/guidelines)) | Agrees with John's desktop ruling (Keep English visible) |

Not followed: rounded corners, tinted surfaces and Google's shadows (the site stays flat), and Google's 48dp, since 44px is
Apple's figure and the phone in question is an iPhone.

## Other readers

- **Alpheios** (Greek and Latin, web): a tap gives lemmas, morphology and short definitions, with icons for the long
  definition ([texts.alpheios.net](https://texts.alpheios.net/)). Short first, the full entry on request.
- **Kindle**: press and hold; a definition appears, and more definitions scroll
  ([MakeUseOf, 2021](https://www.makeuseof.com/how-to-see-word-definitions-on-kindle/)). The full entry is a separate step.
- **Kobo**: press and hold, and the word is underlined
  ([Kobo help](https://help.kobo.com/hc/en-us/articles/360017639893)).
- **Not found:** an official page describing the look of Look Up on iPhone or of Apple Books' definitions. Nothing here relies on them.
