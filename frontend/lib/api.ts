import supabase from "@/lib/supabase";

const apiBaseUrl = process.env.EXPO_PUBLIC_API_BASE_URL;

if (!apiBaseUrl) {
  throw new Error("Missing EXPO_PUBLIC_API_BASE_URL");
}

type HttpMethod = "GET" | "POST" | "PATCH" | "DELETE";

type JsonValue = string | number | boolean | null | JsonObject | JsonArray;

interface JsonObject {
  [key: string]: JsonValue;
}

type JsonArray = JsonValue[];

export class ApiError extends Error {
  public readonly status: number;
  public readonly details: string;

  constructor(message: string, status: number, details: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.details = details;
  }
}

function buildUrl(path: string): string {
  if (path.startsWith("http://") || path.startsWith("https://")) {
    return path;
  }

  const normalizedBaseUrl = apiBaseUrl.endsWith("/") ? apiBaseUrl.slice(0, -1) : apiBaseUrl;
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${normalizedBaseUrl}${normalizedPath}`;
}

async function getAuthorizationHeader(): Promise<string> {
  const {
    data: { session }
  } = await supabase.auth.getSession();

  const accessToken = session?.access_token;
  return `Bearer ${accessToken ?? ""}`;
}

async function request<TResponse, TBody extends JsonValue | undefined = undefined>(
  method: HttpMethod,
  path: string,
  body?: TBody
): Promise<TResponse> {
  const authorizationHeader = await getAuthorizationHeader();

  const headers: Record<string, string> = {
    "Content-Type": "application/json"
  };

  headers.Authorization = authorizationHeader;

  const response = await fetch(buildUrl(path), {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body)
  });

  const responseText = await response.text();

  if (!response.ok) {
    throw new ApiError(`Request failed: ${method} ${path}`, response.status, responseText);
  }

  if (!responseText) {
    return undefined as TResponse;
  }

  return JSON.parse(responseText) as TResponse;
}

export async function apiGet<TResponse>(path: string): Promise<TResponse> {
  return request<TResponse>("GET", path);
}

export async function apiPost<TResponse, TBody extends JsonValue>(
  path: string,
  body: TBody
): Promise<TResponse> {
  return request<TResponse, TBody>("POST", path, body);
}

export async function apiPatch<TResponse, TBody extends JsonValue>(
  path: string,
  body: TBody
): Promise<TResponse> {
  return request<TResponse, TBody>("PATCH", path, body);
}

export async function apiDelete<TResponse>(path: string): Promise<TResponse> {
  return request<TResponse>("DELETE", path);
}
