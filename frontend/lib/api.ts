import { useAuthStore } from "@/stores/authStore";

const apiBaseUrl = process.env.EXPO_PUBLIC_API_BASE_URL;

if (!apiBaseUrl) {
  console.warn("[API] Missing EXPO_PUBLIC_API_BASE_URL. API calls are disabled until this is set.");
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

  if (!apiBaseUrl) {
    throw new Error("Missing EXPO_PUBLIC_API_BASE_URL");
  }

  const normalizedBaseUrl = apiBaseUrl.endsWith("/") ? apiBaseUrl.slice(0, -1) : apiBaseUrl;
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${normalizedBaseUrl}${normalizedPath}`;
}

function getAuthorizationHeader(): string | null {
  const token = useAuthStore.getState().session?.access_token;
  return token ? `Bearer ${token}` : null;
}

async function request<TResponse, TBody extends JsonValue | undefined = undefined>(
  method: HttpMethod,
  path: string,
  body?: TBody
): Promise<TResponse> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json"
  };

  const authorizationHeader = getAuthorizationHeader();
  if (authorizationHeader) {
    headers.Authorization = authorizationHeader;
  }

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
