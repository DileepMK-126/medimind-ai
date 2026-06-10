export const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000"

if (!process.env.NEXT_PUBLIC_API_URL) {
  console.warn(
    "NEXT_PUBLIC_API_URL is not set. Falling back to http://127.0.0.1:8000. " +
    "Set NEXT_PUBLIC_API_URL in your environment for production."
  )
}

export async function fetchJson<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBaseUrl}${path}`, options)

  if (!response.ok) {
    const errorText = await response.text()
    throw new Error(errorText || "API request failed")
  }

  return response.json()
}
