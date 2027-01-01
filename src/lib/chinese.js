/**
 * Chinese has no spaces, so a browser would break a large heading in the middle of a word. This puts a mark between two words
 * of a heading, and the styles let it break only there or after a comma. Small words stay with their neighbours: the ones in
 * LEANS with what stands before, every other single letter with what follows. So a word that the browser does not know and
 * takes apart, such as 停損, is whole again. A number stays with what it counts.
 * src/middleware.ts calls it for the pages, python/cards.py for the pictures of links.
 */
const split = new Intl.Segmenter('zh-Hant', { granularity: 'word' });
const LEANS = '的了嗎呢吧裡上下中內外前後們者之時日費商器值價撤';
export const breaks = (/** @type {string} */ text) => text
  .replace(new RegExp(`(?<=\\d) (?=\\p{Script=Han})|(?<=[A-Za-z]) (?=[${LEANS}])`, 'gu'), '\u00a0')
  .replace(/\p{Script=Han}{4,}/gu, (signs) => {
    const words = [...split.segment(signs)].map((x) => x.segment);
    return words.map((word, i) => (i && words[i - 1].length > 1 && !LEANS.includes(word) ? '<wbr>' : '') + word).join('');
  });
