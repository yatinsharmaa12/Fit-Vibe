export type GraphQLErrorItem = {
  message: string;
  extensions?: {
    code?: string;
    details?: string[];
  };
};

export async function graphqlRequest<
  TData,
  TVariables extends Record<string, unknown> = Record<string, unknown>
>(query: string, variables?: TVariables): Promise<TData> {
  const response = await fetch('/api/graphql', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify({ query, variables }),
  });

  const payload = (await response.json().catch(() => null)) as {
    data?: TData | null;
    errors?: GraphQLErrorItem[];
  } | null;

  if (payload?.errors?.length) {
    throw new Error(payload.errors[0]?.message || 'GraphQL request failed');
  }

  if (!response.ok || !payload?.data) {
    throw new Error('GraphQL request failed');
  }

  return payload.data;
}
