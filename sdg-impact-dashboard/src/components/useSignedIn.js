import { useSyncExternalStore } from 'react'
import { getAccessToken, subscribeToAuth } from '../services/apiClient'

export default function useSignedIn() {
  return Boolean(useSyncExternalStore(subscribeToAuth, getAccessToken))
}
