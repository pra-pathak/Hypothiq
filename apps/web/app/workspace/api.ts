export async function api(path: string, body?: unknown, method?: string) {
  let token = localStorage.getItem("hypothiq-local");
  if (!token) {
    token = Array.from(crypto.getRandomValues(new Uint8Array(32)), (b) =>
      b.toString(16).padStart(2, "0"),
    ).join("");
    localStorage.setItem("hypothiq-local", token);
  }
  const multipart = body instanceof FormData;
  const response = await fetch(
    (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api/v1") + path,
    {
      method: method || (body ? "POST" : "GET"),
      headers: {
        Authorization: "Bearer " + token,
        ...(multipart ? {} : { "Content-Type": "application/json" }),
      },
      body: multipart ? body : JSON.stringify(body),
      cache: "no-store",
    },
  );
  const data = await response.json();
  if (!response.ok)
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "Check the required fields and numeric ranges.",
    );
  return data;
}
export type Target = {
  n_a: number;
  n_b: number;
  achieved_power: number;
  final_days: number | null;
  enrollment_days: number | null;
  method: string;
  warnings: string[];
  curve: [number, number][];
};
export type Locked = {
  id: string;
  version: number;
  digest: string;
  experiment: string;
  created_at: string;
  spec: {
    title: string;
    hypothesis: string;
    primary: string;
    retrospective: boolean;
    target: Target;
  };
};
