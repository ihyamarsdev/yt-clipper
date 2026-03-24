import { ClipJobManager } from "../../components/ClipJobManager";

export default function ClipsPage() {
  return (
    <main className="page-shell page-shell-top">
      <div className="bg-mesh" />
      <div className="manager-shell">
        <ClipJobManager />
      </div>
    </main>
  );
}
