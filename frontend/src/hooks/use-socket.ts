import { useEffect, useRef, useState } from 'react'
import { io, Socket } from 'socket.io-client'
import { api } from '@/lib/axios'

function useSocket() {
  const socketRef = useRef<Socket | null>(null)
  const [connected, setConnected] = useState(false)

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) return

    const socket = io(import.meta.env.VITE_WS_URL || 'http://localhost:8000', {
      auth: { token },
      transports: ['websocket'],
    })

    socket.on('connect', () => setConnected(true))
    socket.on('disconnect', () => setConnected(false))

    socketRef.current = socket

    return () => {
      socket.disconnect()
      socketRef.current = null
    }
  }, [])

  const sendMessage = (roomId: string, message: string) => {
    socketRef.current?.emit('chat:message', { roomId, message })
  }

  const joinRoom = (roomId: string) => {
    socketRef.current?.emit('chat:join', roomId)
  }

  return { connected, sendMessage, joinRoom, socket: socketRef.current }
}

export { useSocket }
