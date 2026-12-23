// The site and its maker as schema.org records, shared by the home and About
// pages so the two cannot disagree. `sameAs` ties the author to the profiles a
// search engine already knows.
export const AUTHOR_LD = {
  '@type': 'Person',
  name: 'John H. Boyer',
  url: 'https://johnhboyer.com/',
  affiliation: { '@type': 'CollegeOrUniversity', name: 'Loyola University New Orleans' },
  sameAs: [
    'https://github.com/johnhboyer-sys',
    'https://loyno.academia.edu/JohnHBoyer',
    'https://lyceum.institute/about/faculty/john-boyer/',
    'https://x.com/johnhboyer',
  ],
};

export const siteLd = (url: string, description: string) => ({
  '@type': 'WebSite',
  name: 'The Aristotle Reader',
  alternateName: 'Aristotle in Greek & English',
  url,
  description,
  inLanguage: ['en', 'grc'],
  isAccessibleForFree: true,
  about: { '@type': 'Person', name: 'Aristotle', sameAs: 'https://www.wikidata.org/wiki/Q868' },
  author: AUTHOR_LD,
});
