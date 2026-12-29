import { useEffect, useState } from "react";

const apiUrl = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export function App() {
  const [status, setStatus] = useState("Verificando API...");
  const [healthy, setHealthy] = useState<boolean | null>(null);
  useEffect(() => {
    fetch(`${apiUrl}/health`).then((response) => {
      if (!response.ok) throw new Error("API indisponível");
      return response.json() as Promise<{ status: string }>;
    }).then((data) => {
      setStatus(data.status === "ok" ? "API online" : "API respondeu com status inesperado");
      setHealthy(data.status === "ok");
    }).catch(() => { setStatus("API offline"); setHealthy(false); });
  }, []);
  return <main className="page"><section className="card"><p className="eyebrow">PROJETO GESTÃO</p><h1>Gestão comercial para consultoras</h1><p className="description">A estrutura inicial está pronta para evoluir com clientes, produtos, vendas, estoque e finanças.</p><div className={`status ${healthy === true ? "online" : healthy === false ? "offline" : "checking"}`}><span aria-hidden="true">●</span> {status}</div></section></main>;
}

