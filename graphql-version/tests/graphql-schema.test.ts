import { describe, expect, it, vi } from 'vitest';

vi.mock('@/lib/auth', () => ({
  getSessionUser: vi.fn().mockResolvedValue(null),
  authOptions: {},
}));

vi.mock('@/utils/db', () => ({
  default: vi.fn(),
}));

import { createFitVibeYoga } from '@/lib/graphql/yoga';

async function runGraphQL(query: string, variables?: Record<string, unknown>) {
  const yoga = createFitVibeYoga();
  const response = await yoga.fetch('http://localhost:3000/api/graphql', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, variables }),
  });
  return {
    status: response.status,
    body: (await response.json()) as {
      data?: Record<string, unknown> | null;
      errors?: Array<{ message: string; extensions?: { code?: string } }>;
    },
  };
}

describe('GraphQL API', () => {
  it('serves the public health query', async () => {
    const { status, body } = await runGraphQL(`query { health { status timestamp } }`);
    expect(status).toBe(200);
    expect(body.errors).toBeUndefined();
    expect(body.data?.health).toMatchObject({ status: 'ok' });
  });

  it('rejects unauthenticated protected queries and mutations', async () => {
    const protectedQueries = [
      `query { me { id points calories tokens rank } }`,
      `query { leaderboard { id name points } }`,
      `query { products { slug name price } }`,
      `query { myPoses { id name } }`,
      `query { challenges { id title completed } }`,
    ];

    for (const query of protectedQueries) {
      const { status, body } = await runGraphQL(query);
      expect(status).toBe(401);
      expect(body.errors?.[0]?.message).toBe('Authentication required');
      expect(body.errors?.[0]?.extensions?.code).toBe('UNAUTHENTICATED');
    }

    const { status, body } = await runGraphQL(
      `mutation { startChallenge(challengeId: "five-rep") { message } }`
    );
    expect(status).toBe(401);
    expect(body.errors?.[0]?.message).toBe('Authentication required');
    expect(body.errors?.[0]?.extensions?.code).toBe('UNAUTHENTICATED');
  });

  it('validates input on public auth mutations before hitting the database', async () => {
    const otpResult = await runGraphQL(
      `mutation SendOtp($email: String!) { sendOtp(email: $email) { message } }`,
      { email: 'not-an-email' }
    );
    expect(otpResult.status).toBe(400);
    expect(otpResult.body.errors?.[0]?.message).toBe('A valid email address is required');
    expect(otpResult.body.errors?.[0]?.extensions?.code).toBe('BAD_USER_INPUT');

    const registerResult = await runGraphQL(
      `mutation Register($input: RegisterInput!) { register(input: $input) { message } }`,
      {
        input: {
          name: 'A',
          email: 'bad-email',
          password: 'short',
          otp: '123',
        },
      }
    );
    expect(registerResult.status).toBe(400);
    expect(registerResult.body.errors?.[0]?.message).toBe('Invalid registration details');
    expect(registerResult.body.errors?.[0]?.extensions?.code).toBe('BAD_USER_INPUT');
  });
});
