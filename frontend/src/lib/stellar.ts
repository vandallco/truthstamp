// ─── TruthStamp — Stellar Client ───
//
// Maneja la conexion con Freighter wallet.
// El anclaje on-chain se hace desde el backend al registrar.

import {
  isConnected,
  getAddress,
} from '@stellar/freighter-api'

const STELLAR_EXPLORER = 'https://stellar.expert/explorer/testnet'

// ─── Conexion de wallet ───

export async function connectWallet(): Promise<{
  connected: boolean
  publicKey?: string
  error?: string
}> {
  try {
    const connectedResult = await isConnected()
    if (!connectedResult.isConnected) {
      return {
        connected: false,
        error: 'Freighter no detectado. Instala la extension de Freighter.',
      }
    }

    const result = await getAddress()
    if ('error' in result && result.error) {
      return {
        connected: false,
        error: (result as { errorMessage?: string }).errorMessage || 'Error al conectar',
      }
    }

    return {
      connected: true,
      publicKey: (result as { address?: string }).address,
    }
  } catch {
    return {
      connected: false,
      error: 'Error al conectar con Freighter',
    }
  }
}

export async function getPublicKey(): Promise<string | null> {
  try {
    const connectedResult = await isConnected()
    if (!connectedResult.isConnected) return null

    const result = await getAddress()
    if ('error' in result && result.error) return null

    return (result as { address?: string }).address ?? null
  } catch {
    return null
  }
}

// ─── Formatear links al explorer ───

export function explorerLink(txHash: string): string {
  return `${STELLAR_EXPLORER}/tx/${txHash}`
}

export function accountLink(publicKey: string): string {
  return `${STELLAR_EXPLORER}/account/${publicKey}`
}

// ─── Verificar si Freighter esta instalado ───

export async function hasFreighter(): Promise<boolean> {
  try {
    const result = await isConnected()
    return result.isConnected
  } catch {
    return false
  }
}
