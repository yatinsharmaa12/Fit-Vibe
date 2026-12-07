import { createGraphQLError as yogaCreateGraphQLError } from 'graphql-yoga';

export type GraphQLErrorCode =
  | 'UNAUTHENTICATED'
  | 'FORBIDDEN'
  | 'BAD_USER_INPUT'
  | 'NOT_FOUND'
  | 'CONFLICT'
  | 'TOO_MANY_REQUESTS'
  | 'SERVICE_UNAVAILABLE'
  | 'INTERNAL_SERVER_ERROR';

export const EXPOSED_ERROR_CODES = new Set<string>([
  'UNAUTHENTICATED',
  'FORBIDDEN',
  'BAD_USER_INPUT',
  'NOT_FOUND',
  'CONFLICT',
  'TOO_MANY_REQUESTS',
  'SERVICE_UNAVAILABLE',
]);

export function createGraphQLError(
  message: string,
  code: GraphQLErrorCode,
  status: number,
  extra?: Record<string, unknown>
) {
  return yogaCreateGraphQLError(message, {
    extensions: {
      code,
      http: { status },
      ...extra,
    },
  });
}

export const authRequiredError = () =>
  createGraphQLError('Authentication required', 'UNAUTHENTICATED', 401);

export const badInputError = (message: string, details?: string[]) =>
  createGraphQLError(message, 'BAD_USER_INPUT', 400, details ? { details } : undefined);

export const forbiddenError = (message: string) =>
  createGraphQLError(message, 'FORBIDDEN', 403);

export const notFoundError = (message: string) =>
  createGraphQLError(message, 'NOT_FOUND', 404);

export const conflictError = (message: string) =>
  createGraphQLError(message, 'CONFLICT', 409);

export const rateLimitedError = (message: string) =>
  createGraphQLError(message, 'TOO_MANY_REQUESTS', 429);

export const serviceUnavailableError = (message: string) =>
  createGraphQLError(message, 'SERVICE_UNAVAILABLE', 503);

export const internalServerError = (message: string) =>
  createGraphQLError(message, 'INTERNAL_SERVER_ERROR', 500);
