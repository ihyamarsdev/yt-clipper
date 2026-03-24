import { SourceVideoManager } from "../../components/SourceVideoManager";

export default function ManagerPage() {
  return (
    <main className="page-shell page-shell-top">
      <div className="bg-mesh" />
      <div className="manager-shell">
        <SourceVideoManager />
      </div>
    </main>
  );
}
