import { useMutation } from '@tanstack/react-query'
import { useState, type FormEvent } from 'react'
import { apiPost } from '../api/client'
import type { components } from '../api/schema'
import { EstimateNotice } from '../components/EstimateNotice'
import { usePersona } from '../components/persona'

type CoachReply = components['schemas']['CoachReply']

interface Message {
  role: 'user' | 'coach'
  text: string
}

const SUGGESTIONS = ['Why is my score low?', 'What should I do first?', 'Should I apply for a new loan?']

export function CoachPage() {
  const { personaId } = usePersona()
  return <Coach key={personaId} personaId={personaId} />
}

function Coach({ personaId }: { personaId: string }) {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const ask = useMutation({
    mutationFn: (message: string) => apiPost<CoachReply>(`/personas/${personaId}/coach`, { message }),
    onSuccess: (data) => setMessages((m) => [...m, { role: 'coach', text: data.reply }]),
    onError: () =>
      setMessages((m) => [...m, { role: 'coach', text: 'Sorry, I could not answer that right now.' }]),
  })

  function send(text: string) {
    const message = text.trim()
    if (!message || ask.isPending) return
    setMessages((m) => [...m, { role: 'user', text: message }])
    setInput('')
    ask.mutate(message)
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault()
    send(input)
  }

  return (
    <div className="max-w-3xl space-y-4">
      <h1 className="text-2xl font-semibold">Credit coach</h1>
      <EstimateNotice>
        This coach is rule-based and answers only from your own (mock) profile. It is not financial advice.
      </EstimateNotice>

      <div className="flex flex-wrap gap-2">
        {SUGGESTIONS.map((s) => (
          <button key={s} type="button" onClick={() => send(s)} className="rounded-full border border-slate-300 bg-white px-3 py-1 text-sm">
            {s}
          </button>
        ))}
      </div>

      <ol aria-live="polite" className="space-y-3">
        {messages.map((m, i) => (
          <li
            key={i}
            className={`max-w-[85%] rounded-lg px-4 py-2 text-sm ${
              m.role === 'user' ? 'ml-auto bg-indigo-600 text-white' : 'border border-slate-200 bg-white'
            }`}
          >
            <span className="sr-only">{m.role === 'user' ? 'You: ' : 'Coach: '}</span>
            {m.text}
          </li>
        ))}
        {ask.isPending && <li className="text-sm text-slate-500">Coach is typing…</li>}
      </ol>

      <form onSubmit={onSubmit} className="flex gap-2">
        <label htmlFor="coach-input" className="sr-only">
          Ask the coach
        </label>
        <input
          id="coach-input"
          value={input}
          maxLength={500}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about your score…"
          className="min-w-0 flex-1 rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
        />
        <button type="submit" className="rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white">
          Send
        </button>
      </form>
    </div>
  )
}
