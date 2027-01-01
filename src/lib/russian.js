/** Russian typography for the finished page (src/middleware.ts): a short word never ends a line, and a dash never starts one. «ИИ» is no such word. */
const short = /(?<=^|[\s(«„\u00a0>])(?!ИИ )(?!(?:же|ли|бы|б|ж) )([а-яё]{1,2}) (?=\S|$)/giu;
const words = (/** @type {string} */ s) => s
  .replace(short, '$1\u00a0')
  .replace(/ (?=(?:же|ли|бы|б|ж)(?:[\s.,;:?!»)]|$))/gu, '\u00a0')
  .replace(/ (?=[—–] )/gu, '\u00a0')
  .replace(/(?<=\d) (?=(?:ч|мин|млн|млрд|тыс|R|ATR|января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря|год[ауе]?|лет|дн|из)(?:[\s.,;:)]|$))/gu, '\u00a0');

/** Everything between the tags of a page, except for scripts, styles, code and the head. */
export const typeset = (/** @type {string} */ html) => {
  const body = html.indexOf('<body');
  return html.slice(0, body) + html.slice(body).replace(/<(script|style|pre|code|textarea)\b[\s\S]*?<\/\1>|<[^>]*>|[^<]+/g, (part) => (part[0] === '<' ? part : words(part)));
};
