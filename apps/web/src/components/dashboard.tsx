import { AgendaCard } from "@/components/agenda-card";
import { AssistantCard } from "@/components/assistant-card";
import { EmailsCard } from "@/components/emails-card";
import { TasksCard } from "@/components/tasks-card";

export const Dashboard = () => (
  <main className="mx-auto flex min-h-full max-w-6xl flex-col gap-6 p-6">
    <header>
      <h1 className="text-2xl font-semibold text-slate-900">Mon organisation</h1>
      <p className="mt-1 text-sm text-slate-500">
        Vos tâches, votre agenda et vos e-mails au même endroit.
      </p>
    </header>
    <div className="grid gap-6 lg:grid-cols-3">
      <TasksCard />
      <AgendaCard />
      <EmailsCard />
    </div>
    <AssistantCard />
  </main>
);
