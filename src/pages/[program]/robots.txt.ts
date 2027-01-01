import { PROGRAMS } from '../../lib/help';
import { robots } from '../../lib/sitemap';
import type { Program } from '../../lib/site';

export const getStaticPaths = () => PROGRAMS.map((program) => ({ params: { program } }));
export const GET = ({ params }: { params: { program: Program } }) => robots(params.program);
