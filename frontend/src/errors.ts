type ValidationError = { loc?: (string | number)[]; msg?: string };
const fieldNames: Record<string, string> = { nome: "Nome", telefone: "Telefone", data_nascimento: "Data de nascimento", cliente_id: "Cliente", itens: "Itens", nome_produto: "Nome do produto", quantidade: "Quantidade", custo_unitario: "Custo unitário", preco_unitario: "Preço unitário", valor_recebido: "Valor recebido", forma_pagamento: "Forma de pagamento", data_pagamento: "Data do pagamento", descricao: "Descrição", valor: "Valor", data_despesa: "Data da despesa" };
function fieldName(loc: (string | number)[] = []) { const key = [...loc].reverse().find(part => typeof part === "string") as string | undefined; return key ? fieldNames[key] ?? key : "Campo"; }
function translateMessage(message: string, field?: string) {
  if (field === "telefone") return "Informe um telefone válido com DDD (celular com 9 dígitos ou fixo com 8 dígitos).";
  if (field === "data_nascimento") return "A data de nascimento não pode estar no futuro.";
  if (field === "valor_recebido") return "Informe um valor maior que zero.";
  if (field === "forma_pagamento") return "Selecione uma forma de pagamento válida.";
  if (field === "data_pagamento" || field === "data_despesa") return "Informe uma data válida.";
  if (field === "quantidade") return "Informe uma quantidade maior que zero.";
  if (field === "nome_produto") return "Informe o nome do produto.";
  if (message.toLowerCase().includes("duplicate") || message.toLowerCase().includes("jÃ¡ existe")) return "Este telefone já está cadastrado.";
  return message.replace(/^Value error,?\s*/i, "").trim() || "Confira os dados informados.";
}
export type ApiErrorInfo = { message: string; fields: Record<string, string> };
export async function readApiError(response: Response): Promise<ApiErrorInfo> {
  const body: unknown = await response.json().catch(() => null); const detail = (body as { detail?: unknown } | null)?.detail; const fields: Record<string, string> = {};
  if (Array.isArray(detail)) { const messages = detail.map((entry: ValidationError | unknown) => { if (typeof entry === "string") return entry; const item = entry as ValidationError; const key = String(item.loc && item.loc.length ? item.loc[item.loc.length - 1] : ""); const message = translateMessage(item.msg ?? "Confira este campo.", key); if (key) fields[key] = message; return `${fieldName(item.loc)}: ${message}`; }); return { message: [...new Set(messages)].join(" ") || "Confira os campos informados.", fields }; }
  if (response.status >= 500) return { message: "Ocorreu um erro interno. Tente novamente mais tarde.", fields };
  if (typeof detail === "string") return { message: detail, fields }; if (detail && typeof detail === "object") return { message: "A API retornou um erro de validação. Confira os campos informados.", fields }; return { message: "Não foi possível concluir a operação. Confira os dados e tente novamente.", fields };
}
export function connectionError(error: unknown) { return error instanceof TypeError ? "Não foi possível conectar à API. Verifique se o servidor está em execução." : error instanceof Error ? error.message : "Não foi possível concluir a operação."; }
export function decimalValue(value: string) { const normalized = value.trim(); return normalized.includes(",") ? normalized.replace(/\./g, "").replace(",", ".") : normalized; }
