import type { IUser } from '@/models/user';
import { getSessionUser } from '@/lib/auth';
import { authRequiredError } from '@/lib/graphql/errors';

export type GraphQLContext = {
  clientIp: string;
  getCurrentUser: () => Promise<IUser | null>;
  requireUser: () => Promise<IUser>;
};

export function extractClientIp(request: Request): string {
  const forwarded = request.headers.get('x-forwarded-for');
  if (forwarded) {
    return forwarded.split(',')[0]?.trim() || 'unknown';
  }
  return request.headers.get('x-real-ip') || 'unknown';
}

export function createGraphQLContext(request: Request): GraphQLContext {
  let cachedUserPromise: Promise<IUser | null> | null = null;

  const getCurrentUser = () => {
    if (!cachedUserPromise) {
      cachedUserPromise = getSessionUser();
    }
    return cachedUserPromise;
  };

  const requireUser = async () => {
    const user = await getCurrentUser();
    if (!user) {
      throw authRequiredError();
    }
    return user;
  };

  return {
    clientIp: extractClientIp(request),
    getCurrentUser,
    requireUser,
  };
}
