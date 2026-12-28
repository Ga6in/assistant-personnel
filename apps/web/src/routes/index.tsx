import { createFileRoute } from "@tanstack/react-router";

import { Dashboard } from "@/components/dashboard";

const Home = () => <Dashboard />;

export const Route = createFileRoute("/")({
  component: Home,
});
