import { slug } from '../../../lib/blog';
import { parts, PROGRAMS, topics, type Program } from '../../../lib/help';

export const getStaticPaths = () => PROGRAMS.map((program) => ({ params: { program } }));

/** What the search of a help reads: for every topic its address, title, description, other words, and its parts as anchor, heading and text. */
export async function GET({ params }: { params: { program: Program } }) {
  const all = await Promise.all((await topics(params.program)).map(async (t) => [slug(t.id), t.data.title, t.data.description, t.data.words, (await parts(t)).map((x) => [x.id, x.head, x.text])]));
  return new Response(JSON.stringify(all), { headers: { 'Content-Type': 'application/json' } });
}
