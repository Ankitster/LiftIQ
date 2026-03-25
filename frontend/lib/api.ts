import { supabase } from "@/lib/supabase";

const apiBaseUrl = process.env.EXPO_PUBLIC_API_BASE_URL;

if (!apiBaseUrl) {
  throw new Error("EXPO_PUBLIC_API_BASE_URL is not set.");
}

type JsonBody = Record<string, unknown> | unknown[];

interface ApiRequestConfig<TBody> {
  path: string;
  method: "GET" | "POST" | "PATCH" | "DELETE";
  body?: TBody;
  headers?: HeadersInit;
}

async function getAuthToken(): Promise<string> {
  const { data, error } = await supabase.auth.getSession();

  if (error) {
    throw new Error(error.message);
  }

  const token = data.session?.access_token;

  if (!token) {
    throw new Error("No active Supabase session. Please sign in again.");
  }

  return token;
}

async function request<TResponse, TBody = undefined>(
  config: ApiRequestConfig<TBody>
): Promise<TResponse> {
  const token = await getAuthToken();
  const url = `${apiBaseUrl}${config.path}`;

  const headers = new Headers(config.headers ?? {});
  headers.set("Authorization", `Bearer ${token}`);

  const init: RequestInit = {
    method: config.method,
    headers
  };

  if (config.body !== undefined) {
    headers.set("Content-Type", "application/json");
    init.body = JSON.stringify(config.body);
  }

  const response = await fetch(url, init);

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || `Request failed with status ${response.status}.`);
  }

  if (response.status === 204) {
    return undefined as TResponse;
  }

  const contentType = response.headers.get("content-type") ?? "";
  if (contentType.includes("application/json")) {
    return (await response.json()) as TResponse;
  }

  const text = await response.text();
  return text as unknown as TResponse;
}

export async function apiGet<TResponse>(path: string, headers?: HeadersInit): Promise<TResponse> {
  return request<TResponse>({
    path,
    method: "GET",
    headers
  });
}

export async function apiPost<TResponse, TBody extends JsonBody>(
  path: string,
  body: TBody,
  headers?: HeadersInit
): Promise<TResponse> {
  return request<TResponse, TBody>({
    path,
    method: "POST",
    body,
    headers
  });
}

export async function apiPatch<TResponse, TBody extends JsonBody>(
  path: string,
  body: TBody,
  headers?: HeadersInit
): Promise<TResponse> {
  return request<TResponse, TBody>({
    path,
    method: "PATCH",
    body,
    headers
  });
}

export async function apiDelete<TResponse>(path: string, headers?: HeadersInit): Promise<TResponse> {
  return request<TResponse>({
    path,
    method: "DELETE",
    headers
  });
}
