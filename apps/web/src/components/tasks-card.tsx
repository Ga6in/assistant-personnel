import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import type { FormEvent } from "react";

import {
  createTask,
  deleteTask,
  listTasks,
  updateTask,
} from "@/api/generated/sdk.gen";
import type { TaskResponse, TaskUpdate } from "@/api/generated/types.gen";
import { unwrap } from "@/api/unwrap";

type UpdateInput = { id: string } & TaskUpdate;

const TaskRow = ({
  task,
  onUpdate,
  onDelete,
  pending,
}: {
  task: TaskResponse;
  onUpdate: (input: UpdateInput) => void;
  onDelete: (id: string) => void;
  pending: boolean;
}) => {
  const [title, setTitle] = useState(task.title);

  const saveTitle = () => {
    const value = title.trim();
    if (value === "" || value === task.title) {
      setTitle(task.title);
      return;
    }
    onUpdate({ id: task.id, title: value });
  };

  return (
    <li className="flex items-center gap-3 rounded-lg border border-slate-100 p-2">
      <span aria-hidden="true" className="text-slate-400">
        –
      </span>
      <input
        type="checkbox"
        checked={task.completed}
        disabled={pending}
        onChange={(event) => onUpdate({ id: task.id, completed: event.target.checked })}
        aria-label={`Marquer ${task.title} comme ${task.completed ? "à faire" : "terminée"}`}
        className="h-4 w-4 accent-slate-900"
      />
      <input
        value={title}
        disabled={pending}
        onChange={(event) => setTitle(event.target.value)}
        onBlur={saveTitle}
        onKeyDown={(event) => {
          if (event.key === "Enter") event.currentTarget.blur();
        }}
        aria-label={`Modifier ${task.title}`}
        className={`min-w-0 flex-1 rounded px-1 py-1 text-sm outline-none focus:ring-2 focus:ring-slate-300 ${
          task.completed ? "text-slate-400 line-through" : "text-slate-800"
        }`}
      />
      <button
        type="button"
        disabled={pending}
        onClick={() => onDelete(task.id)}
        className="text-xs text-slate-400 hover:text-red-600 disabled:opacity-50"
      >
        Supprimer
      </button>
    </li>
  );
};

export const TasksCard = () => {
  const queryClient = useQueryClient();
  const [newTitle, setNewTitle] = useState("");
  const { data: tasks = [], isLoading, error } = useQuery({
    queryKey: ["tasks"],
    queryFn: () => unwrap(listTasks({ throwOnError: true })),
  });

  const invalidate = () => queryClient.invalidateQueries({ queryKey: ["tasks"] });
  const createMutation = useMutation({
    mutationFn: (title: string) =>
      unwrap(createTask({ body: { title }, throwOnError: true })),
    onSuccess: invalidate,
  });
  const updateMutation = useMutation({
    mutationFn: ({ id, ...body }: UpdateInput) =>
      unwrap(updateTask({ path: { task_id: id }, body, throwOnError: true })),
    onSuccess: invalidate,
  });
  const deleteMutation = useMutation({
    mutationFn: (id: string) =>
      unwrap(deleteTask({ path: { task_id: id }, throwOnError: true })),
    onSuccess: invalidate,
  });

  const pending =
    createMutation.isPending || updateMutation.isPending || deleteMutation.isPending;
  const submit = (event: FormEvent) => {
    event.preventDefault();
    const title = newTitle.trim();
    if (title === "") return;
    createMutation.mutate(title, { onSuccess: () => setNewTitle("") });
  };

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-lg font-semibold text-slate-900">Tâches</h2>
        <span className="text-xs text-slate-400">{tasks.length}</span>
      </div>
      {isLoading ? <p className="text-sm text-slate-500">Chargement…</p> : null}
      {error ? (
        <p className="text-sm text-red-600">
          {error instanceof Error ? error.message : "Impossible de charger les tâches."}
        </p>
      ) : null}
      <ul className="flex flex-col gap-2">
        {tasks.map((task) => (
          <TaskRow
            key={task.id}
            task={task}
            pending={pending}
            onUpdate={(input) => updateMutation.mutate(input)}
            onDelete={(id) => deleteMutation.mutate(id)}
          />
        ))}
      </ul>
      {tasks.length === 0 && !isLoading && !error ? (
        <p className="mb-3 text-sm text-slate-500">Aucune tâche pour le moment.</p>
      ) : null}
      <form onSubmit={submit} className="mt-4 flex gap-2">
        <input
          value={newTitle}
          onChange={(event) => setNewTitle(event.target.value)}
          placeholder="Nouvelle tâche"
          aria-label="Nouvelle tâche"
          className="min-w-0 flex-1 rounded-lg border border-slate-200 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-slate-300"
        />
        <button
          type="submit"
          disabled={pending || newTitle.trim() === ""}
          className="rounded-lg bg-slate-900 px-3 py-2 text-sm font-medium text-white disabled:opacity-50"
        >
          Ajouter
        </button>
      </form>
    </section>
  );
};
