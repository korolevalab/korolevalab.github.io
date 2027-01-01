/** The sheet: one line of names, twenty trades, one line of totals. The formulas use no comma and no number with a point, so that they work in a spreadsheet of any language. */
const names = ['Trade', 'When', 'Market', 'Toss (1 buy, -1 sell)', 'Dollars', 'Bid at the start', 'Ask at the start', 'Price at the start', 'Bid at the end', 'Ask at the end', 'Price at the end', 'Fees', 'Units', 'Before costs', 'Spread', 'After costs', 'Check (0 is right)'];
export function rows(tosses: number[]): string[][] {
  const out = [names];
  for (let i = 0; i < 20; i++) {
    const n = i + 2;
    out.push([String(i + 1), '', '', tosses.length ? String(tosses[i]) : '', '1000', '', '', '', '', '', '', '0', `=E${n}*2/(F${n}+G${n}+(F${n}+G${n}=0))`, `=M${n}*D${n}*(I${n}+J${n}-F${n}-G${n})/2`, `=M${n}*(G${n}-F${n}+J${n}-I${n})/2`, `=M${n}*D${n}*(K${n}-H${n})-L${n}`, `=(ABS(N${n}-P${n}-O${n}-L${n})>1/200)*1`]);
  }
  out.push(['Total', ...Array(10).fill(''), ...['L', 'M', 'N', 'O', 'P', 'Q'].map((c) => (c === 'M' ? '' : `=SUM(${c}2:${c}21)`))]);
  return out;
}
