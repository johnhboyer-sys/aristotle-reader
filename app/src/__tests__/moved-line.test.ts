import { expect, it } from 'vitest';
import { movedTo } from '../lib/moved-line';

const columns = {
  '1377a': [{ book: 1, lo: 1, hi: 32 }],
  '1377b': [{ book: 1, lo: 1, hi: 12 }, { book: 2, lo: 16, hi: 32 }],
  '1378a': [{ book: 2, lo: 1, hi: 34 }],
};

it.each([
  [1, '1377b:20', 2],
  [1, '1378a5', 2],      // the reader's own hash
  [1, '1378a', 2],       // and the one it writes with the Greek hidden
  [2, '1377b:12', 1],
])('a link to book %i for %s opens book %i', (book, cite, to) => {
  expect(movedTo(book, cite, columns)).toBe(to);
});

it.each([
  [1, '1377b:12'], [2, '1377b:16'], [1, '1377b'], [2, '1378a5'],
  [1, '1377b:14'],       // no such line in either book
  [1, '9999b1'], [1, 'ch-1-15'], [1, ''],
])('a link to book %i for %s stays', (book, cite) => {
  expect(movedTo(book, cite, columns)).toBeNull();
});
