/** What a contract on Yes or No is worth when some of the people who trade with you know the answer. The same sums as in python/insider.py. Everything is in cents and in people out of a hundred. */
export interface Case { believe: number; know: number; price: number; fee: number }

/** Of a hundred people who sell you a Yes, `know` know that it's worth nothing. Of a hundred who buy one from you, `know` know that it's worth a dollar. */
export const pays = (c: Case) => (c.believe * (100 - c.know)) / 100;
export const buy = (c: Case) => pays(c) - c.fee;
export const sell = (c: Case) => pays(c) + c.know + c.fee;

/** The number of knowers in a hundred that eats the advantage at the market's price, for the side that looks better. */
export function spoils(c: Case) {
  if (c.price + c.fee < c.believe) return { side: 'buy' as const, know: 100 * (1 - (c.price + c.fee) / c.believe) };
  if (c.price - c.fee > c.believe) return { side: 'sell' as const, know: (100 * (c.price - c.fee - c.believe)) / (100 - c.believe) };
  return null;
}

export const say = (v: number, digits = 1) => String(Number((Math.sign(v) * Math.floor(Math.abs(v) * 10 ** digits + .5 + 1e-9)) / 10 ** digits));
export const cents = (v: number) => `${say(v)} ${say(v) === '1' ? 'cent' : 'cents'}`;

export function verdict(c: Case) {
  const s = spoils(c), at = `At ${cents(c.price)}`;
  if (!s) return { head: `${at} no side pays`, rest: c.fee && c.price !== c.believe ? 'The fee is as large as your disagreement with the market.' : 'You agree with the market, so there is nothing to win from it.' };
  const name = s.side === 'buy' ? 'buying' : 'selling', left = s.side === 'buy' ? buy(c) - c.price : c.price - sell(c), most = say(Math.floor(s.know * 10 + 1e-9) / 10);
  if (Math.abs(left) < .05) return { head: `${at} ${name} a Yes comes out even`, rest: 'One more who knows, and it loses.' };
  if (left > 0) return { head: `${at} ${name} a Yes pays`, rest: `By ${cents(left)} on average. That ends when more than ${most} in 100 know.` };
  return { head: `${at} ${name} a Yes loses`, rest: `By ${cents(-left)} on average, although you think it's too ${s.side === 'buy' ? 'cheap' : 'dear'}. It would pay with fewer than ${most} in 100 who know.` };
}

/** One square for each of a hundred people: those who know, the guessers whose contract comes true, and the rest. */
export const crowd = (c: Case) => { const a = Math.round(c.know), b = Math.round(c.know + pays(c)); return Array.from({ length: 100 }, (_, k) => (k < a ? 'knows' : k < b ? 'true' : '')); };
