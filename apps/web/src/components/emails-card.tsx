import { useQuery } from "@tanstack/react-query";

import { listEmails } from "@/api/generated/sdk.gen";
import { unwrap } from "@/api/unwrap";

export const EmailsCard = () => {
  const { data: emails = [], isLoading, error } = useQuery({
    queryKey: ["emails"],
    queryFn: () => unwrap(listEmails({ throwOnError: true })),
  });

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-4 flex items-center justify-between gap-2">
        <h2 className="text-lg font-semibold text-slate-900">E-mails</h2>
        <a
          href="https://mail.google.com/mail/u/0/#inbox"
          target="_blank"
          rel="noreferrer"
          className="text-xs font-medium text-slate-500 hover:text-slate-900"
        >
          Ouvrir Gmail
        </a>
      </div>
      {isLoading ? <p className="text-sm text-slate-500">Chargement…</p> : null}
      {error ? (
        <p className="text-sm text-red-600">
          {error instanceof Error ? error.message : "Impossible de charger les e-mails."}
        </p>
      ) : null}
      <ul className="flex flex-col gap-2">
        {emails.map((email) => (
          <li
            key={email.id}
            className="rounded-lg border border-slate-100 p-3"
          >
            <p className="truncate text-sm font-medium text-slate-800">{email.sender}</p>
            <p className="truncate text-sm text-slate-600">{email.subject}</p>
          </li>
        ))}
      </ul>
      {emails.length === 0 && !isLoading && !error ? (
        <p className="text-sm text-slate-500">Aucun e-mail dans la boîte de réception.</p>
      ) : null}
    </section>
  );
};
