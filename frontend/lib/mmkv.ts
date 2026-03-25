import { MMKV } from "react-native-mmkv";

export type StorageValue = string | number | boolean | null;

export const storage = new MMKV();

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

export default storage;
