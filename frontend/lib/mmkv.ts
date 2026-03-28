import { MMKV } from "react-native-mmkv";

export type StorageValue = string | number | boolean | null;

interface StorageEngine {
  getString: (key: string) => string | undefined;
  set: (key: string, value: string | number | boolean) => void;
  delete: (key: string) => void;
}

const memoryStorage = new Map<string, string>();

function createStorage(): StorageEngine {
  try {
    return new MMKV();
  } catch (_error: unknown) {
    console.warn(
      "[MMKV] Native MMKV module is unavailable. Falling back to in-memory storage for this session."
    );

    return {
      getString: (key: string): string | undefined => {
        return memoryStorage.get(key);
      },
      set: (key: string, value: string | number | boolean): void => {
        memoryStorage.set(key, String(value));
      },
      delete: (key: string): void => {
        memoryStorage.delete(key);
      }
    };
  }
}

export const storage: StorageEngine = createStorage();

export function setItem<T extends StorageValue>(key: string, value: T): void {
  storage.set(key, JSON.stringify(value));
}

export function getItem<T extends StorageValue>(key: string): T | null {
  const rawValue = storage.getString(key);

  if (rawValue === undefined) {
    return null;
  }

  return JSON.parse(rawValue) as T;
}

export function removeItem(key: string): void {
  storage.delete(key);
}
