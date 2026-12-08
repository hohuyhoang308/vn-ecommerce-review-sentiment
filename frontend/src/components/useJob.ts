import { useEffect, useRef, useState } from 'react'
import { message } from '../api'

export function useJob<T>() {
  const active = useRef<AbortController | null>(null)
  const [result, setResult] = useState<T | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => () => active.current?.abort(), [])

  function reset() {
    active.current?.abort()
    active.current = null
    setResult(null)
    setError('')
    setBusy(false)
  }

  async function run(task: (signal: AbortSignal) => Promise<T>) {
    active.current?.abort()
    const controller = new AbortController()
    active.current = controller
    setBusy(true)
    setError('')
    setResult(null)
    try {
      const value = await task(controller.signal)
      if (!controller.signal.aborted) setResult(value)
    } catch (cause) {
      if (!controller.signal.aborted) setError(message(cause))
    } finally {
      if (active.current === controller) {
        active.current = null
        setBusy(false)
      }
    }
  }

  return { result, busy, error, reset, run }
}
