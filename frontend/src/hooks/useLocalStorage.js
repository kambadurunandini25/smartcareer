import { useEffect, useState } from 'react'

// Like useState, but the value is saved in the browser (survives page refresh).
export function useLocalStorage(key, initialValue) {
  const [value, setValue] = useState(() => {
    try {
      const saved = localStorage.getItem(key)
      return saved ? JSON.parse(saved) : initialValue
    } catch {
      return initialValue
    }
  })
  useEffect(() => {
    try { localStorage.setItem(key, JSON.stringify(value)) } catch { /* storage may be blocked */ }
  }, [key, value])
  return [value, setValue]
}
