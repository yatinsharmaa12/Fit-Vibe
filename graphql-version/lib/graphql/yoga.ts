import { createYoga, maskError } from 'graphql-yoga';
import { schema } from '@/lib/graphql/schema';
import { createGraphQLContext } from '@/lib/graphql/context';
import { EXPOSED_ERROR_CODES } from '@/lib/graphql/errors';

type ErrorLike = {
  extensions?: Record<string, unknown>;
  originalError?: {
    extensions?: Record<string, unknown>;
  };
};

export function createFitVibeYoga() {
  return createYoga({
    schema,
    context: ({ request }) => createGraphQLContext(request),
    graphqlEndpoint: '/api/graphql',
    fetchAPI: { Response },
    maskedErrors: {
      maskError(error, message, isDev) {
        if (error && typeof error === 'object') {
          const errObj = error as ErrorLike;
          const code = errObj.extensions?.code ?? errObj.originalError?.extensions?.code;
          if (typeof code === 'string' && EXPOSED_ERROR_CODES.has(code)) {
            return error as Error;
          }
        }
        return maskError(error, message, isDev);
      },
    },
  });
}
