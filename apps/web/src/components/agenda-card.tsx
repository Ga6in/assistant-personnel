import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import type { FormEvent } from "react";

import {
  createAgendaEvent,
  listAgenda,
  updateAgendaEvent,
} from "@/api/generated/sdk.gen";
import type {
  AgendaEventCreate,
  AgendaEventUpdate,
  CalendarEvent,
} from "@/api/generated/types.gen";
import { unwrap } from "@/api/unwrap";

type EventForm = {
  id?: string;
  summary: string;
  date: string;
  start: string;
  end: string;
};

const timeZone = Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC";

const localDate = (date: Date) => {
  const offset = date.getTimezoneOffset();
  return new Date(date.getTime() - offset * 60_000).toISOString().slice(0, 10);
};

const eventStartValue = (event: CalendarEvent) =>
  event.start.dateTime ?? (event.start.date ? `${event.start.date}T00:00` : "");

const eventEndValue = (event: CalendarEvent) =>
  event.end.dateTime ?? (event.end.date ? `${event.end.date}T00:00` : "");

const formatTime = (event: CalendarEvent) => {
  if (event.start.date && !event.start.dateTime) return "Toute la journée";
  const value = eventStartValue(event);
  if (value === "") return "";
  return new Intl.DateTimeFormat("fr-FR", {
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(value));
};

const emptyForm = (): EventForm => ({
  summary: "",
  date: localDate(new Date()),
  start: "09:00",
  end: "10:00",
});

export const AgendaCard = () => {
  const queryClient = useQueryClient();
  const [form, setForm] = useState<EventForm>(emptyForm);
  const [formError, setFormError] = useState("");
  const { data, isLoading, error } = useQuery({
    queryKey: ["agenda", timeZone],
    queryFn: () =>
      unwrap(listAgenda({ query: { timeZone }, throwOnError: true })),
  });
  const events = data?.events ?? [];

  const invalidate = () => queryClient.invalidateQueries({ queryKey: ["agenda"] });
  const createMutation = useMutation({
    mutationFn: (body: AgendaEventCreate) =>
      unwrap(createAgendaEvent({ body, throwOnError: true })),
    onSuccess: invalidate,
  });
  const updateMutation = useMutation({
    mutationFn: ({ id, body }: { id: string; body: AgendaEventUpdate }) =>
      unwrap(updateAgendaEvent({ path: { event_id: id }, body, throwOnError: true })),
    onSuccess: invalidate,
  });

  const pending = createMutation.isPending || updateMutation.isPending;
  const editEvent = (event: CalendarEvent) => {
    const start = eventStartValue(event);
    const end = eventEndValue(event);
    setForm({
      id: event.id,
      summary: event.summary ?? "",
      date: start.slice(0, 10),
      start: start.slice(11, 16) || "09:00",
      end: end.slice(11, 16) || "10:00",
    });
    setFormError("");
  };

  const submit = (event: FormEvent) => {
    event.preventDefault();
    const summary = form.summary.trim();
    if (summary === "") return;
    const startDate = new Date(`${form.date}T${form.start}:00`);
    const endDate = new Date(`${form.date}T${form.end}:00`);
    if (Number.isNaN(startDate.getTime()) || Number.isNaN(endDate.getTime())) {
      setFormError("Date ou heure invalide.");
      return;
    }
    if (endDate <= startDate) {
      setFormError("L’heure de fin doit être après le début.");
      return;
    }
    const body = {
      summary,
      startTime: startDate.toISOString(),
      endTime: endDate.toISOString(),
      timeZone,
    };
    setFormError("");
    if (form.id) {
      updateMutation.mutate(
        { id: form.id, body },
        { onSuccess: () => setForm(emptyForm()) },
      );
    } else {
      createMutation.mutate(body, { onSuccess: () => setForm(emptyForm()) });
    }
  };

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-4 flex items-center justify-between gap-2">
        <h2 className="text-lg font-semibold text-slate-900">Agenda du jour</h2>
        <a
          href="https://calendar.google.com/calendar/u/0/r/day"
          target="_blank"
          rel="noreferrer"
          className="text-xs font-medium text-slate-500 hover:text-slate-900"
        >
          Ouvrir Google Calendar
        </a>
      </div>
      {isLoading ? <p className="text-sm text-slate-500">Chargement…</p> : null}
      {error ? (
        <p className="text-sm text-red-600">
          {error instanceof Error ? error.message : "Impossible de charger l’agenda."}
        </p>
      ) : null}
      <ul className="flex flex-col gap-2">
        {events.map((event) => (
          <li
            key={event.id}
            className="flex items-center justify-between gap-3 rounded-lg border border-slate-100 p-2"
          >
            <div className="min-w-0">
              <p className="truncate text-sm font-medium text-slate-800">
                {event.summary || "(sans titre)"}
              </p>
              <p className="text-xs text-slate-500">{formatTime(event)}</p>
            </div>
            <button
              type="button"
              onClick={() => editEvent(event)}
              className="text-xs text-slate-400 hover:text-slate-900"
            >
              Modifier
            </button>
          </li>
        ))}
      </ul>
      {events.length === 0 && !isLoading && !error ? (
        <p className="mb-3 text-sm text-slate-500">Aucun événement aujourd’hui.</p>
      ) : null}
      <form onSubmit={submit} className="mt-4 flex flex-col gap-2">
        <input
          value={form.summary}
          onChange={(event) => setForm({ ...form, summary: event.target.value })}
          placeholder={form.id ? "Modifier l’événement" : "Nouvel événement"}
          aria-label="Titre de l’événement"
          className="rounded-lg border border-slate-200 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-slate-300"
        />
        <div className="grid grid-cols-3 gap-2">
          <input
            type="date"
            value={form.date}
            onChange={(event) => setForm({ ...form, date: event.target.value })}
            aria-label="Date de l’événement"
            className="rounded-lg border border-slate-200 px-2 py-2 text-sm"
          />
          <input
            type="time"
            value={form.start}
            onChange={(event) => setForm({ ...form, start: event.target.value })}
            aria-label="Heure de début"
            className="rounded-lg border border-slate-200 px-2 py-2 text-sm"
          />
          <input
            type="time"
            value={form.end}
            onChange={(event) => setForm({ ...form, end: event.target.value })}
            aria-label="Heure de fin"
            className="rounded-lg border border-slate-200 px-2 py-2 text-sm"
          />
        </div>
        {formError ? <p className="text-xs text-red-600">{formError}</p> : null}
        <div className="flex gap-2">
          <button
            type="submit"
            disabled={pending || form.summary.trim() === ""}
            className="rounded-lg bg-slate-900 px-3 py-2 text-sm font-medium text-white disabled:opacity-50"
          >
            {form.id ? "Enregistrer" : "Ajouter"}
          </button>
          {form.id ? (
            <button
              type="button"
              onClick={() => {
                setForm(emptyForm());
                setFormError("");
              }}
              className="rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-600"
            >
              Annuler
            </button>
          ) : null}
        </div>
      </form>
    </section>
  );
};
