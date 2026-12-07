import type { NextRequest } from 'next/server';
import { createFitVibeYoga } from '@/lib/graphql/yoga';

const yoga = createFitVibeYoga();

async function handleGraphQL(request: NextRequest) {
  return yoga.fetch(request);
}

export { handleGraphQL as GET, handleGraphQL as POST, handleGraphQL as OPTIONS };
