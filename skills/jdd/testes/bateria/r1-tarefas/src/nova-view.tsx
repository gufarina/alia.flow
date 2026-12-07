export function NovaView({ aoSalvar }) {
  return (
    <form>
      <input name="nome" placeholder="Nome da tarefa" />
      <button type="button" onClick={aoSalvar}>Salvar</button>
    </form>
  )
}
