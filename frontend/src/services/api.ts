import axios from "axios";

import { authSelectors, useAuthStore } from "../store/auth";

const FALLBACK_BASE_URL = "http://localhost:8000";

const normalizeUrl = (raw: string): string => {
  try {
    const origin = typeof window !== "undefined" ? window.location.origin : undefined;
    const url = new URL(raw, origin);
    const isLocalhost = /^(localhost|127\.0\.0\.1|0\.0\.0\.0)$/i.test(url.hostname);
    const browserOnHttps = typeof window !== "undefined" && window.location.protocol === "https:";
    const shouldForceHttps = url.protocol === "http:" && !isLocalhost && (browserOnHttps || import.meta.env.PROD);
    if (shouldForceHttps) {
      url.protocol = "https:";
    }
    return url.toString().replace(/\/$/, "");
  } catch (error) {
    console.warn("Invalid API base URL; falling back to default", error);
    if (raw !== FALLBACK_BASE_URL) {
      return normalizeUrl(FALLBACK_BASE_URL);
    }
    return FALLBACK_BASE_URL.replace(/\/$/, "");
  }
};

const getApiBaseUrl = () => `${normalizeUrl(import.meta.env.VITE_API_BASE_URL ?? FALLBACK_BASE_URL)}/api/v1`;

export const apiClient = axios.create({
  withCredentials: false,
  baseURL: getApiBaseUrl()
});

let isRefreshing = false;
let failedQueue: Array<{
  resolve: (token: string) => void;
  reject: (error: unknown) => void;
}> = [];

const processQueue = (error: unknown, token: string | null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error);
    } else if (token) {
      prom.resolve(token);
    }
  });
  failedQueue = [];
};

apiClient.interceptors.request.use((config) => {
  config.baseURL = getApiBaseUrl();
  const token = authSelectors.accessToken();
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({
            resolve: (token) => {
              if (!originalRequest.headers) {
                originalRequest.headers = {};
              }
              originalRequest.headers.Authorization = `Bearer ${token}`;
              resolve(apiClient(originalRequest));
            },
            reject
          });
        });
      }

      originalRequest._retry = true;
      isRefreshing = true;

      try {
        const refreshToken = authSelectors.refreshToken();
        if (!refreshToken) {
          throw new Error("Missing refresh token");
        }
        const { data } = await apiClient.post<{ access_token: string; refresh_token: string }>(
          "/auth/refresh",
          {
            refresh_token: refreshToken
          }
        );
        useAuthStore.getState().updateAccessToken(data.access_token);
        if (!originalRequest.headers) {
          originalRequest.headers = {};
        }
        originalRequest.headers.Authorization = `Bearer ${data.access_token}`;
        processQueue(null, data.access_token);
        return apiClient(originalRequest);
      } catch (refreshError) {
        processQueue(refreshError, null);
        authSelectors.clear();
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }
    return Promise.reject(error);
  }
);
