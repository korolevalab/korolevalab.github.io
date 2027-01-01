import { PROGRAMS } from '../../lib/help';
import { sitemap } from '../../lib/sitemap';
import type { Program } from '../../lib/site';

export const getStaticPaths = () => PROGRAMS.map((program) => ({ params: { program } }));
export const GET = ({ params }: { params: { program: Program } }) => sitemap(params.program);
