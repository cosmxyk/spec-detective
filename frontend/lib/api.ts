export type HealthResponse = {
  data: {
    status: "ok";
  };
  meta: Record<string, string>;
};

const apiBaseUrl =
  process.env.NEXT_PUBLIC_API_BASE_URL?.trim() || "http://localhost:8001";

export async function getHealth(): Promise<HealthResponse> {
  const response = await fetch(`${apiBaseUrl.replace(/\/+$/, "")}/api/v1/health`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(`Health check failed with status ${response.status}`);
  }

  return (await response.json()) as HealthResponse;
}
