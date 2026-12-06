const Q = [
 { g: 'Level', id: 'how', q: 'How the columns keep level as you scroll (word links off, as most readers will have them)', w: 1152, h: 663, o: [
   ['lv-none', 'As now', 'The columns line up only where each chapter starts. Within a chapter they drift apart, up to a screen. Here: Ethics I.6, near 1096b.'],
   ['lv-prop-click', 'In proportion', 'Within each chapter the other column slides in plain proportion to the one you read. Needs no links, so every translation could have it now. At reading height a word’s partner is a median 67px away (worst tenth 144px), against 214px (858px) now.'],
   ['lv-link-click', 'By the links', 'The word links set the matching points, so a word’s partner is a median 34px away, about a line (worst tenth 101px). A few rough links per chapter do nearly as well, so a cheap model run would serve translations whose links are not good enough to show.']] },
 { g: 'Level', id: 'lead', q: 'Which column leads (the other slides to match)', w: 1152, h: 663, o: [
   ['lv-link-g', 'Greek', 'The Greek scrolls as the page does; the English slides.'],
   ['lv-link-e', 'English', 'The English scrolls as the page does; the Greek slides.'],
   ['lv-link-click', 'The language clicked', 'Greek to start. Click a word in either column and that column leads; the word stays where it is and the other column levels around it. A click on Greek still opens the dictionary, as now.']] },
 { g: 'Phone', id: 'phone', q: 'A phone held sideways', w: 812, h: 375, o: [
   ['lv-none', 'As now', 'The columns drift apart within a chapter.'],
   ['lv-link-click', 'By the links, the language tapped leads', 'The reading line sits a third of the way down the screen.']] },
];
