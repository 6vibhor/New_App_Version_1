import { useCallback, useEffect, useState } from "react";

function readStorage(key: string, fallback: string): string {
  if (!key || typeof window === "undefined") return fallback;
  try {
    const stored = window.localStorage.getItem(key);
    return stored !== null ? stored : fallback;
  } catch {
    return fallback;
  }
}

function writeStorage(key: string, value: string): void {
  if (!key || typeof window === "undefined") return;
  try {
    if (value === "") {
      window.localStorage.removeItem(key);
    } else {
      window.localStorage.setItem(key, value);
    }
  } catch {
    // Ignore storage quota or private-mode restrictions
  }
}

/**
 * Race-free session-scoped localStorage hook.
 * Associates every state snapshot with its storage key so rapid key transitions
 * (e.g. sessionA -> sessionB) immediately read the target key and never
 * overwrite the new session's saved value with the previous session's state.
 */
export function useSessionLocalStorage(
  key: string,
  defaultValue = "",
): [string, (val: string) => void] {
  const [state, setState] = useState<{ key: string; value: string }>(() => ({
    key,
    value: readStorage(key, defaultValue),
  }));

  let activeValue = state.value;
  if (state.key !== key) {
    activeValue = readStorage(key, defaultValue);
    setState({ key, value: activeValue });
  }

  useEffect(() => {
    if (!key || state.key !== key) return;
    writeStorage(key, state.value);
  }, [key, state.key, state.value]);

  const setValue = useCallback(
    (val: string) => {
      setState({ key, value: val });
    },
    [key],
  );

  return [activeValue, setValue];
}
