import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import type { FormEvent } from "react";

import { chatWithAssistant } from "@/api/generated/sdk.gen";
import { unwrap } from "@/api/unwrap";

type Message = {
  role: "user" | "assistant";
  content: string;
};

export const AssistantCard = () => {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content: "Bonjour ! Que voulez-vous organiser aujourd’hui ?",
    },
  ]);

  const mutation = useMutation({
    mutationFn: (message: string) =>
      unwrap(chatWithAssistant({ body: { message }, throwOnError: true })),
    onSuccess: (data) => {
      setMessages((current) => [
        ...current,
        { role: "assistant", content: data.response },
      ]);
    },
    onError: (error) => {
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content:
            error instanceof Error
              ? error.message
              : "L’assistant est momentanément indisponible.",
        },
      ]);
    },
  });

  const submit = (event: FormEvent) => {
    event.preventDefault();
    const message = input.trim();
    if (message === "" || mutation.isPending) return;
    setMessages((current) => [...current, { role: "user", content: message }]);
    setInput("");
    mutation.mutate(message);
  };

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold text-slate-900">Assistant</h2>
      <div className="flex max-h-72 flex-col gap-2 overflow-y-auto pr-1">
        {messages.map((message, index) => (
          <div
            key={`${message.role}-${index}`}
            className={`max-w-[85%] rounded-xl px-3 py-2 text-sm ${
              message.role === "user"
                ? "self-end bg-slate-900 text-white"
                : "self-start bg-slate-100 text-slate-800"
            }`}
          >
            {message.content}
          </div>
        ))}
        {mutation.isPending ? (
          <p className="text-xs text-slate-400">L’assistant réfléchit…</p>
        ) : null}
      </div>
      <form onSubmit={submit} className="mt-4 flex gap-2">
        <input
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder="Posez une question…"
          aria-label="Message pour l’assistant"
          className="min-w-0 flex-1 rounded-lg border border-slate-200 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-slate-300"
        />
        <button
          type="submit"
          disabled={mutation.isPending || input.trim() === ""}
          className="rounded-lg bg-slate-900 px-3 py-2 text-sm font-medium text-white disabled:opacity-50"
        >
          Envoyer
        </button>
      </form>
    </section>
  );
};
